
from werkzeug.security import generate_password_hash
from db import get_db_connection
from getpass import getpass

email = "karthik@gmail.com"

new_password = getpass("Enter your new password: ")

if len(new_password) < 6:
    print("Password must contain at least 6 characters.")
else:
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        hashed_password = generate_password_hash(new_password)

        cursor.execute(
            "UPDATE donors SET password = %s WHERE email = %s",
            (hashed_password, email)
        )

        connection.commit()

        if cursor.rowcount > 0:
            print("Karthik donor password updated successfully!")
        else:
            print("Donor account not found.")

    except Exception as e:
        if connection:
            connection.rollback()
        print("Error:", e)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()
