from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash
from db import get_db_connection

app = Flask(__name__)
CORS(app)


@app.route("/")
def home():
    return "LifeLine Backend is Running Successfully!"


# DONOR REGISTRATION API
@app.route("/api/donor/register", methods=["POST"])
def donor_register():
    data = request.get_json() or {}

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

    if availability not in ["Available", "Not Available"]:
        return jsonify({"message": "Invalid availability value"}), 400

    hashed_password = generate_password_hash(password)
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        sql = """
            INSERT INTO donors
            (full_name, email, password, phone, date_of_birth,
             gender, blood_group, city, address, availability)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            full_name, email, hashed_password, phone, date_of_birth,
            gender, blood_group, city, address, availability
        )
        cursor.execute(sql, values)
        connection.commit()
        return jsonify({
            "message": "Donor registered and saved successfully!"
        }), 201
    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({
            "message": "Registration failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# SEEKER REGISTRATION API
@app.route("/api/seeker/register", methods=["POST"])
def seeker_register():
    data = request.get_json() or {}

    full_name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")
    phone = data.get("phone")
    city = data.get("city")

    if not all([full_name, email, password, phone, city]):
        return jsonify({"message": "Please fill all required fields"}), 400

    hashed_password = generate_password_hash(password)
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        sql = """
            INSERT INTO seekers (full_name, email, password, phone, city)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (full_name, email, hashed_password, phone, city))
        connection.commit()
        seeker_id = cursor.lastrowid
        return jsonify({
            "message": "Seeker registered successfully!",
            "seeker_id": seeker_id
        }), 201
    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({
            "message": "Seeker registration failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# SEEKER LOGIN API
@app.route("/api/seeker/login", methods=["POST"])
def seeker_login():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message": "Please enter email and password"}), 400

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM seekers WHERE email = %s", (email,))
        seeker = cursor.fetchone()

        if seeker is None:
            return jsonify({"message": "Email not registered"}), 401
        if not check_password_hash(seeker["password"], password):
            return jsonify({"message": "Incorrect password"}), 401

        return jsonify({
            "message": "Login successful!",
            "seeker": {
                "seeker_id": seeker["seeker_id"],
                "full_name": seeker["full_name"],
                "email": seeker["email"],
                "phone": seeker["phone"],
                "city": seeker["city"]
            }
        }), 200
    except Exception as e:
        return jsonify({
            "message": "Login failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ADMIN LOGIN API
@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message": "Please enter email and password"}), 400

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admins WHERE email = %s", (email,))
        admin = cursor.fetchone()

        if admin is None:
            return jsonify({"message": "Admin email not registered"}), 401
        if not check_password_hash(admin["password"], password):
            return jsonify({"message": "Incorrect password"}), 401

        return jsonify({
            "message": "Admin login successful!",
            "admin": {
                "admin_id": admin["admin_id"],
                "full_name": admin["full_name"],
                "email": admin["email"],
                "role": admin["role"]
            }
        }), 200
    except Exception as e:
        return jsonify({
            "message": "Admin login failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# DONOR LOGIN API
@app.route("/api/donor/login", methods=["POST"])
def donor_login():
    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message": "Please enter email and password"}), 400

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM donors WHERE email = %s", (email,))
        donor = cursor.fetchone()

        if donor is None:
            return jsonify({"message": "Email not registered"}), 401
        if not check_password_hash(donor["password"], password):
            return jsonify({"message": "Incorrect password"}), 401

        return jsonify({
            "message": "Login successful!",
            "donor": {
                "donor_id": donor["donor_id"],
                "full_name": donor["full_name"],
                "email": donor["email"],
                "phone": donor["phone"],
                "blood_group": donor["blood_group"],
                "city": donor["city"],
                "availability": donor["availability"]
            }
        }), 200
    except Exception as e:
        return jsonify({
            "message": "Login failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# CREATE BLOOD REQUEST API
@app.route("/api/blood-request/create", methods=["POST"])
def create_blood_request():
    data = request.get_json() or {}
    seeker_id = data.get("seeker_id")
    blood_group = data.get("blood_group")
    units_required = data.get("units_required")
    hospital_name = data.get("hospital_name")
    city = data.get("city")
    required_date = data.get("required_date")
    additional_details = data.get("additional_details")

    if not all([
        seeker_id, blood_group, units_required,
        hospital_name, city, required_date
    ]):
        return jsonify({"message": "Please fill all required fields"}), 400

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        sql = """
            INSERT INTO blood_requests
            (seeker_id, blood_group, units_required, hospital_name,
             city, required_date, additional_details)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            seeker_id, blood_group, units_required, hospital_name,
            city, required_date, additional_details
        )
        cursor.execute(sql, values)
        connection.commit()
        return jsonify({
            "message": "Blood request submitted successfully!"
        }), 201
    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({
            "message": "Blood request submission failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# GET SEEKER BLOOD REQUESTS API
@app.route("/api/seeker/requests/<int:seeker_id>", methods=["GET"])
def get_seeker_requests(seeker_id):
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT *
            FROM blood_requests
            WHERE seeker_id = %s
            ORDER BY created_at DESC
        """, (seeker_id,))
        requests_list = cursor.fetchall()

        for item in requests_list:
            if item.get("required_date"):
                item["required_date"] = str(item["required_date"])
            if item.get("created_at"):
                item["created_at"] = str(item["created_at"])

        return jsonify({
            "message": "Blood requests fetched successfully!",
            "requests": requests_list
        }), 200
    except Exception as e:
        return jsonify({
            "message": "Failed to fetch blood requests",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ADMIN DASHBOARD API
@app.route("/api/admin/dashboard", methods=["GET"])
def admin_dashboard():
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                COUNT(*) AS total_donors,
                SUM(CASE WHEN availability = 'Available' THEN 1 ELSE 0 END)
                    AS available_donors,
                COUNT(DISTINCT blood_group) AS blood_groups
            FROM donors
        """)
        donor_stats = cursor.fetchone()

        cursor.execute("SELECT COUNT(*) AS total_seekers FROM seekers")
        seeker_stats = cursor.fetchone()

        cursor.execute("""
            SELECT COUNT(*) AS total_requests,
                   SUM(CASE WHEN request_status = 'Pending' THEN 1 ELSE 0 END)
                       AS pending_requests
            FROM blood_requests
        """)
        request_stats = cursor.fetchone()

        cursor.execute("""
            SELECT donor_id, full_name, blood_group, city, phone, availability
            FROM donors
            ORDER BY donor_id DESC
        """)
        donors = cursor.fetchall()

        return jsonify({
            "message": "Admin dashboard data fetched successfully!",
            "total_donors": donor_stats["total_donors"],
            "available_donors": donor_stats["available_donors"] or 0,
            "blood_groups": donor_stats["blood_groups"],
            "total_seekers": seeker_stats["total_seekers"],
            "total_requests": request_stats["total_requests"],
            "pending_requests": request_stats["pending_requests"] or 0,
            "donors": donors
        }), 200
    except Exception as e:
        return jsonify({
            "message": "Admin dashboard loading failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# SEARCH BLOOD DONORS API
@app.route("/api/donors/search", methods=["GET"])
def search_donors():
    blood_group = request.args.get("blood_group")
    city = request.args.get("city")

    connection = None
    cursor = None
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
        return jsonify({
            "message": "Donors fetched successfully!",
            "donors": donors
        }), 200
    except Exception as e:
        return jsonify({
            "message": "Donor search failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# UPDATE DONOR AVAILABILITY API
@app.route("/api/donor/availability", methods=["PUT"])
def update_donor_availability():
    data = request.get_json() or {}
    donor_id = data.get("donor_id")
    availability = data.get("availability")

    if not donor_id or availability not in ["Available", "Not Available"]:
        return jsonify({
            "message": "Invalid donor ID or availability"
        }), 400

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE donors
            SET availability = %s
            WHERE donor_id = %s
        """, (availability, donor_id))
        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"message": "Donor not found or no change made"}), 404

        return jsonify({
            "message": "Availability updated successfully!"
        }), 200
    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({
            "message": "Update failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ADMIN - VIEW ALL BLOOD REQUESTS API
@app.route("/api/admin/blood-requests", methods=["GET"])
def get_all_blood_requests():
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT
                br.request_id,
                s.full_name AS seeker_name,
                s.phone AS seeker_phone,
                br.blood_group,
                br.units_required,
                br.hospital_name,
                br.city,
                br.required_date,
                br.additional_details,
                br.request_status,
                br.created_at
            FROM blood_requests br
            JOIN seekers s ON br.seeker_id = s.seeker_id
            ORDER BY br.created_at DESC
        """)
        requests_list = cursor.fetchall()

        for item in requests_list:
            if item["required_date"]:
                item["required_date"] = str(item["required_date"])
            if item["created_at"]:
                item["created_at"] = str(item["created_at"])

        return jsonify({
            "message": "Blood requests fetched successfully!",
            "requests": requests_list
        }), 200
    except Exception as e:
        return jsonify({
            "message": "Failed to fetch blood requests",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ADMIN - DELETE DONOR API
@app.route("/api/admin/delete-donor/<int:donor_id>", methods=["DELETE"])
def delete_donor(donor_id):
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM donors WHERE donor_id = %s", (donor_id,))
        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"message": "Donor not found"}), 404

        return jsonify({"message": "Donor deleted successfully!"}), 200
    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({
            "message": "Donor deletion failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ADMIN - EDIT DONOR DETAILS API
@app.route("/api/admin/update-donor", methods=["PUT"])
def update_donor():
    data = request.get_json() or {}
    donor_id = data.get("donor_id")
    full_name = data.get("full_name")
    phone = data.get("phone")
    blood_group = data.get("blood_group")
    city = data.get("city")
    availability = data.get("availability")

    if not all([donor_id, full_name, phone, blood_group, city, availability]):
        return jsonify({"message": "All donor details are required"}), 400
    if availability not in ["Available", "Not Available"]:
        return jsonify({"message": "Invalid availability status"}), 400

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE donors
            SET full_name = %s,
                phone = %s,
                blood_group = %s,
                city = %s,
                availability = %s
            WHERE donor_id = %s
        """, (
            full_name, phone, blood_group, city, availability, donor_id
        ))
        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({
                "message": "Donor not found or no changes made"
            }), 404

        return jsonify({
            "message": "Donor details updated successfully!"
        }), 200
    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({
            "message": "Donor update failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ADMIN - VIEW ALL SEEKERS API
@app.route("/api/admin/seekers", methods=["GET"])
def get_all_seekers():
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT seeker_id, full_name, email, phone, city, created_at
            FROM seekers
            ORDER BY seeker_id DESC
        """)
        seekers = cursor.fetchall()

        for seeker in seekers:
            if seeker["created_at"]:
                seeker["created_at"] = str(seeker["created_at"])

        return jsonify({"seekers": seekers}), 200
    except Exception as e:
        return jsonify({
            "message": "Unable to fetch seekers",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# ADMIN - UPDATE BLOOD REQUEST STATUS API
@app.route("/api/admin/update-request-status", methods=["PUT"])
def update_blood_request_status():
    data = request.get_json() or {}

    request_id = data.get("request_id")
    request_status = data.get("request_status")
    allowed_status = ["Pending", "Approved", "Completed", "Cancelled"]

    if not request_id or request_status not in allowed_status:
        return jsonify({
            "message": "Invalid request ID or status"
        }), 400

    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE blood_requests
            SET request_status = %s
            WHERE request_id = %s
        """, (request_status, request_id))
        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({
                "message": "Request not found or status unchanged"
            }), 404

        return jsonify({
            "message": "Blood request status updated successfully!"
        }), 200
    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({
            "message": "Status update failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

# ADMIN - EDIT SEEKER DETAILS API

@app.route("/api/admin/update-seeker", methods=["PUT"])
def update_seeker():

    data = request.get_json() or {}

    seeker_id = data.get("seeker_id")
    full_name = data.get("full_name")
    phone = data.get("phone")
    city = data.get("city")

    if not all([seeker_id, full_name, phone, city]):
        return jsonify({
            "message": "All seeker details are required"
        }), 400

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE seekers
            SET full_name = %s,
                phone = %s,
                city = %s
            WHERE seeker_id = %s
        """, (full_name, phone, city, seeker_id))

        if cursor.rowcount == 0:
            cursor.execute(
                "SELECT seeker_id FROM seekers WHERE seeker_id = %s",
                (seeker_id,)
            )

            if cursor.fetchone() is None:
                return jsonify({
                    "message": "Seeker not found!"
                }), 404

        connection.commit()

        return jsonify({
            "message": "Seeker details updated successfully!"
        }), 200

    except Exception as e:

        if connection:
            connection.rollback()

        return jsonify({
            "message": "Seeker update failed",
            "error": str(e)
        }), 500

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ADMIN - DELETE SEEKER API
@app.route("/api/admin/delete-seeker/<int:seeker_id>", methods=["DELETE"])
def delete_seeker(seeker_id):
    connection = None
    cursor = None
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Keep seeker records when they have blood requests.
        cursor.execute(
            "SELECT COUNT(*) FROM blood_requests WHERE seeker_id = %s",
            (seeker_id,)
        )
        request_count = cursor.fetchone()[0]

        if request_count > 0:
            return jsonify({
                "message": "Cannot delete seeker because blood requests exist."
            }), 400

        cursor.execute(
            "DELETE FROM seekers WHERE seeker_id = %s",
            (seeker_id,)
        )
        connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"message": "Seeker not found!"}), 404

        return jsonify({"message": "Seeker deleted successfully!"}), 200
    except Exception as e:
        if connection:
            connection.rollback()
        return jsonify({
            "message": "Seeker deletion failed",
            "error": str(e)
        }), 500
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


if __name__ == "__main__":
    app.run(debug=True)
