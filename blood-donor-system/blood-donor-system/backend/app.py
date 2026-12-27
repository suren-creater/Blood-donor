
from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import timedelta
from functools import wraps
import os

from db import get_db_connection


# ==========================================
# FLASK CONFIGURATION
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FRONTEND_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "..", "frontend")
)

app = Flask(
    __name__,
    static_folder=FRONTEND_DIR,
    static_url_path=""
)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "lifeline-local-development-secret"
)

app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_USE_SIGNER"] = True
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)

Session(app)

CORS(
    app,
    supports_credentials=True,
    origins=["http://127.0.0.1:5500", "http://localhost:5500"]
)


# ==========================================
# FRONTEND CONFIGURATION
# ==========================================

FRONTEND_FOLDER = os.path.abspath(
    os.path.join(app.root_path, "..", "frontend")
)


@app.route("/health")
def health():
    return {"status": "ok"}, 200


@app.route("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:filename>")
def frontend_files(filename):
    return send_from_directory(FRONTEND_FOLDER, filename)


# ==========================================
# DATABASE HELPER
# ==========================================

def close_db(cursor=None, connection=None):
    if cursor:
        cursor.close()
    if connection:
        connection.close()


# ==========================================
# AUTHENTICATION DECORATORS
# ==========================================

def role_required(role):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if session.get("user_type") != role:
                return jsonify({
                    "message": f"Unauthorized! {role.title()} login required."
                }), 401
            return func(*args, **kwargs)
        return wrapper
    return decorator


admin_required = role_required("admin")
donor_required = role_required("donor")
seeker_required = role_required("seeker")


# ==========================================
# DONOR REGISTRATION
# ==========================================

@app.route("/api/donor/register", methods=["POST"])
def donor_register():
    data = request.get_json(silent=True) or {}

    full_name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")
    phone = data.get("phone")
    date_of_birth = data.get("date_of_birth")
    gender = data.get("gender")
    blood_group = data.get("blood_group")
    city = data.get("city")
    address = data.get("address")
    availability = data.get("availability", "Available")

    if not all([full_name, email, password, phone, blood_group, city]):
        return jsonify({"message": "Please fill all required fields"}), 400

    if len(password) < 6:
        return jsonify({"message": "Password must contain at least 6 characters"}), 400

    if blood_group not in ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]:
        return jsonify({"message": "Invalid blood group"}), 400

    if availability not in ["Available", "Not Available"]:
        return jsonify({"message": "Invalid availability"}), 400

    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO donors
            (full_name, email, password, phone, date_of_birth,
             gender, blood_group, city, address, availability)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            full_name, email, generate_password_hash(password),
            phone, date_of_birth, gender, blood_group,
            city, address, availability
        ))

        connection.commit()

        return jsonify({"message": "Donor registered successfully!"}), 201

    except Exception as e:
        if connection:
            connection.rollback()
        print("Donor registration error:", e)
        return jsonify({"message": "Registration failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# SEEKER REGISTRATION
# ==========================================

@app.route("/api/seeker/register", methods=["POST"])
def seeker_register():
    data = request.get_json(silent=True) or {}

    full_name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")
    phone = data.get("phone")
    city = data.get("city")

    if not all([full_name, email, password, phone, city]):
        return jsonify({"message": "Please fill all required fields"}), 400

    if len(password) < 6:
        return jsonify({"message": "Password must contain at least 6 characters"}), 400

    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO seekers (full_name, email, password, phone, city)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            full_name, email, generate_password_hash(password), phone, city
        ))

        connection.commit()
        seeker_id = cursor.lastrowid

        session.clear()
        session["user_type"] = "seeker"
        session["seeker_id"] = seeker_id
        session.permanent = True

        return jsonify({
            "message": "Seeker registered successfully!",
            "seeker_id": seeker_id
        }), 201

    except Exception as e:
        if connection:
            connection.rollback()
        print("Seeker registration error:", e)
        return jsonify({"message": "Seeker registration failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# COMMON LOGIN HELPER
# ==========================================

def login_user(table, id_column, role, email, password):
    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            f"SELECT * FROM {table} WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()

        if not user:
            return jsonify({"message": "Email not registered"}), 401

        if not check_password_hash(user["password"], password):
            return jsonify({"message": "Incorrect password"}), 401

        session.clear()
        session["user_type"] = role
        session[f"{role}_id"] = user[id_column]
        session.permanent = True

        result = {
            key: user.get(key)
            for key in user
            if key not in ["password"]
        }

        for key, value in result.items():
            if hasattr(value, "isoformat"):
                result[key] = value.isoformat()

        return jsonify({
            "message": "Login successful!",
            role: result
        }), 200

    except Exception as e:
        print(f"{role.title()} login error:", e)
        return jsonify({"message": "Login failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# DONOR LOGIN
# ==========================================

@app.route("/api/donor/login", methods=["POST"])
def donor_login():
    data = request.get_json(silent=True) or {}

    if not data.get("email") or not data.get("password"):
        return jsonify({"message": "Please enter email and password"}), 400

    return login_user(
        "donors", "donor_id", "donor",
        data["email"], data["password"]
    )


# ==========================================
# SEEKER LOGIN
# ==========================================

@app.route("/api/seeker/login", methods=["POST"])
def seeker_login():
    data = request.get_json(silent=True) or {}

    if not data.get("email") or not data.get("password"):
        return jsonify({"message": "Please enter email and password"}), 400

    return login_user(
        "seekers", "seeker_id", "seeker",
        data["email"], data["password"]
    )


# ==========================================
# ADMIN LOGIN
# ==========================================

@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    data = request.get_json(silent=True) or {}

    if not data.get("email") or not data.get("password"):
        return jsonify({"message": "Please enter email and password"}), 400

    return login_user(
        "admins", "admin_id", "admin",
        data["email"], data["password"]
    )


# ==========================================
# LOGOUT
# ==========================================

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"}), 200


# ==========================================
# CREATE BLOOD REQUEST
# ==========================================

@app.route("/api/blood-request/create", methods=["POST"])
@seeker_required
def create_blood_request():
    data = request.get_json(silent=True) or {}

    blood_group = data.get("blood_group")
    units_required = data.get("units_required")
    hospital_name = data.get("hospital_name")
    city = data.get("city")
    required_date = data.get("required_date")

    if not all([blood_group, units_required, hospital_name, city, required_date]):
        return jsonify({"message": "Please fill all required fields"}), 400

    if blood_group not in ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]:
        return jsonify({"message": "Invalid blood group"}), 400

    try:
        units_required = int(units_required)
        if units_required <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"message": "Units must be a positive number"}), 400

    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO blood_requests
            (seeker_id, blood_group, units_required, hospital_name,
             city, required_date, additional_details)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            session["seeker_id"], blood_group, units_required,
            hospital_name, city, required_date,
            data.get("additional_details")
        ))

        connection.commit()

        return jsonify({"message": "Blood request submitted successfully!"}), 201

    except Exception as e:
        if connection:
            connection.rollback()
        print("Blood request error:", e)
        return jsonify({"message": "Blood request submission failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# SEEKER REQUESTS
# ==========================================

@app.route("/api/seeker/requests/<int:seeker_id>", methods=["GET"])
@seeker_required
def get_seeker_requests(seeker_id):
    if session.get("seeker_id") != seeker_id:
        return jsonify({"message": "Forbidden"}), 403

    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM blood_requests
            WHERE seeker_id = %s
            ORDER BY created_at DESC
        """, (seeker_id,))

        requests_list = cursor.fetchall()

        for item in requests_list:
            for key, value in item.items():
                if hasattr(value, "isoformat"):
                    item[key] = value.isoformat()

        return jsonify({"requests": requests_list}), 200

    except Exception as e:
        print("Seeker requests error:", e)
        return jsonify({"message": "Failed to fetch requests"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# SEARCH DONORS
# ==========================================

@app.route("/api/donors/search", methods=["GET"])
def search_donors():
    blood_group = request.args.get("blood_group")
    city = request.args.get("city")

    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        sql = """
            SELECT donor_id, full_name, phone, blood_group, city, availability
            FROM donors
            WHERE availability = 'Available'
        """

        values = []

        if blood_group:
            sql += " AND blood_group = %s"
            values.append(blood_group)

        if city:
            sql += " AND city LIKE %s"
            values.append("%" + city + "%")

        cursor.execute(sql, tuple(values))
        donors = cursor.fetchall()

        return jsonify({"donors": donors}), 200

    except Exception as e:
        print("Donor search error:", e)
        return jsonify({"message": "Donor search failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# UPDATE DONOR AVAILABILITY
# ==========================================

@app.route("/api/donor/availability", methods=["PUT"])
@donor_required
def update_donor_availability():
    data = request.get_json(silent=True) or {}
    availability = data.get("availability")
    donor_id = session.get("donor_id")

    if availability not in ["Available", "Not Available"]:
        return jsonify({"message": "Invalid availability"}), 400

    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE donors SET availability = %s
            WHERE donor_id = %s
        """, (availability, donor_id))

        if cursor.rowcount == 0:
            return jsonify({"message": "Donor not found"}), 404

        connection.commit()

        return jsonify({"message": "Availability updated successfully!"}), 200

    except Exception as e:
        if connection:
            connection.rollback()
        print("Availability error:", e)
        return jsonify({"message": "Availability update failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@app.route("/api/admin/dashboard", methods=["GET"])
@admin_required
def admin_dashboard():
    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                COUNT(*) AS total_donors,
                COALESCE(SUM(availability = 'Available'), 0) AS available_donors,
                COUNT(DISTINCT blood_group) AS blood_groups
            FROM donors
        """)
        donor_stats = cursor.fetchone()

        cursor.execute("SELECT COUNT(*) AS total_seekers FROM seekers")
        seeker_stats = cursor.fetchone()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_requests,
                COALESCE(SUM(request_status = 'Pending'), 0) AS pending_requests
            FROM blood_requests
        """)
        request_stats = cursor.fetchone()

        cursor.execute("""
            SELECT donor_id, full_name, blood_group, city, phone, availability
            FROM donors ORDER BY donor_id DESC
        """)
        donors = cursor.fetchall()

        return jsonify({
            "total_donors": donor_stats["total_donors"] or 0,
            "available_donors": donor_stats["available_donors"] or 0,
            "blood_groups": donor_stats["blood_groups"] or 0,
            "total_seekers": seeker_stats["total_seekers"] or 0,
            "total_requests": request_stats["total_requests"] or 0,
            "pending_requests": request_stats["pending_requests"] or 0,
            "donors": donors
        }), 200

    except Exception as e:
        print("Admin dashboard error:", e)
        return jsonify({"message": "Dashboard loading failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# ADMIN - ALL BLOOD REQUESTS
# ==========================================

@app.route("/api/admin/blood-requests", methods=["GET"])
@admin_required
def get_all_blood_requests():
    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT br.request_id, s.full_name AS seeker_name,
                   s.phone AS seeker_phone, br.blood_group,
                   br.units_required, br.hospital_name, br.city,
                   br.required_date, br.additional_details,
                   br.request_status, br.created_at
            FROM blood_requests br
            JOIN seekers s ON br.seeker_id = s.seeker_id
            ORDER BY br.created_at DESC
        """)

        requests_list = cursor.fetchall()

        for item in requests_list:
            for key, value in item.items():
                if hasattr(value, "isoformat"):
                    item[key] = value.isoformat()

        return jsonify({"requests": requests_list}), 200

    except Exception as e:
        print("Admin requests error:", e)
        return jsonify({"message": "Failed to fetch requests"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# ADMIN - DELETE DONOR
# ==========================================

@app.route("/api/admin/delete-donor/<int:donor_id>", methods=["DELETE"])
@admin_required
def delete_donor(donor_id):
    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("DELETE FROM donors WHERE donor_id = %s", (donor_id,))

        if cursor.rowcount == 0:
            return jsonify({"message": "Donor not found"}), 404

        connection.commit()
        return jsonify({"message": "Donor deleted successfully!"}), 200

    except Exception as e:
        if connection:
            connection.rollback()
        print("Delete donor error:", e)
        return jsonify({"message": "Donor deletion failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# ADMIN - UPDATE DONOR
# ==========================================

@app.route("/api/admin/update-donor", methods=["PUT"])
@admin_required
def update_donor():
    data = request.get_json(silent=True) or {}

    donor_id = data.get("donor_id")
    full_name = data.get("full_name")
    phone = data.get("phone")
    blood_group = data.get("blood_group")
    city = data.get("city")
    availability = data.get("availability")

    if not all([donor_id, full_name, phone, blood_group, city, availability]):
        return jsonify({"message": "All donor details are required"}), 400

    if blood_group not in ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]:
        return jsonify({"message": "Invalid blood group"}), 400

    if availability not in ["Available", "Not Available"]:
        return jsonify({"message": "Invalid availability"}), 400

    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE donors SET full_name=%s, phone=%s, blood_group=%s,
            city=%s, availability=%s WHERE donor_id=%s
        """, (full_name, phone, blood_group, city, availability, donor_id))

        if cursor.rowcount == 0:
            cursor.execute("SELECT donor_id FROM donors WHERE donor_id=%s", (donor_id,))
            if cursor.fetchone() is None:
                return jsonify({"message": "Donor not found"}), 404

        connection.commit()
        return jsonify({"message": "Donor updated successfully!"}), 200

    except Exception as e:
        if connection:
            connection.rollback()
        print("Update donor error:", e)
        return jsonify({"message": "Donor update failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# ADMIN - ALL SEEKERS
# ==========================================

@app.route("/api/admin/seekers", methods=["GET"])
@admin_required
def get_all_seekers():
    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT seeker_id, full_name, email, phone, city, created_at
            FROM seekers ORDER BY seeker_id DESC
        """)

        seekers = cursor.fetchall()

        for seeker in seekers:
            if seeker.get("created_at"):
                seeker["created_at"] = seeker["created_at"].isoformat()

        return jsonify({"seekers": seekers}), 200

    except Exception as e:
        print("Get seekers error:", e)
        return jsonify({"message": "Unable to fetch seekers"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# ADMIN - UPDATE REQUEST STATUS
# ==========================================

@app.route("/api/admin/update-request-status", methods=["PUT"])
@admin_required
def update_blood_request_status():
    data = request.get_json(silent=True) or {}

    request_id = data.get("request_id")
    request_status = data.get("request_status")

    allowed = ["Pending", "Approved", "Completed", "Cancelled"]

    if not request_id or request_status not in allowed:
        return jsonify({"message": "Invalid request ID or status"}), 400

    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE blood_requests SET request_status = %s
            WHERE request_id = %s
        """, (request_status, request_id))

        if cursor.rowcount == 0:
            cursor.execute("SELECT request_id FROM blood_requests WHERE request_id=%s", (request_id,))
            if cursor.fetchone() is None:
                return jsonify({"message": "Request not found"}), 404

        connection.commit()
        return jsonify({"message": "Request status updated successfully!"}), 200

    except Exception as e:
        if connection:
            connection.rollback()
        print("Status update error:", e)
        return jsonify({"message": "Status update failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# ADMIN - UPDATE SEEKER
# ==========================================

@app.route("/api/admin/update-seeker", methods=["PUT"])
@admin_required
def update_seeker():
    data = request.get_json(silent=True) or {}

    seeker_id = data.get("seeker_id")
    full_name = data.get("full_name")
    phone = data.get("phone")
    city = data.get("city")

    if not all([seeker_id, full_name, phone, city]):
        return jsonify({"message": "All seeker details are required"}), 400

    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE seekers SET full_name=%s, phone=%s, city=%s
            WHERE seeker_id=%s
        """, (full_name, phone, city, seeker_id))

        if cursor.rowcount == 0:
            cursor.execute("SELECT seeker_id FROM seekers WHERE seeker_id=%s", (seeker_id,))
            if cursor.fetchone() is None:
                return jsonify({"message": "Seeker not found"}), 404

        connection.commit()
        return jsonify({"message": "Seeker updated successfully!"}), 200

    except Exception as e:
        if connection:
            connection.rollback()
        print("Update seeker error:", e)
        return jsonify({"message": "Seeker update failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# ADMIN - DELETE SEEKER
# ==========================================

@app.route("/api/admin/delete-seeker/<int:seeker_id>", methods=["DELETE"])
@admin_required
def delete_seeker(seeker_id):
    connection = cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM blood_requests WHERE seeker_id=%s",
            (seeker_id,)
        )

        if cursor.fetchone()[0] > 0:
            return jsonify({
                "message": "Cannot delete seeker because blood requests exist."
            }), 400

        cursor.execute("DELETE FROM seekers WHERE seeker_id=%s", (seeker_id,))

        if cursor.rowcount == 0:
            return jsonify({"message": "Seeker not found"}), 404

        connection.commit()
        return jsonify({"message": "Seeker deleted successfully!"}), 200

    except Exception as e:
        if connection:
            connection.rollback()
        print("Delete seeker error:", e)
        return jsonify({"message": "Seeker deletion failed"}), 500

    finally:
        close_db(cursor, connection)


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
