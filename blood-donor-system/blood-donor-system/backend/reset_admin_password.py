from getpass import getpass
from werkzeug.security import generate_password_hash
from db import get_db_connection

email = "admin@lifeline.com"

password = getpass("Enter new admin password: ")
confirm = getpass("Confirm new admin password: ")

if len(password) < 12:
    print("Password must contain at least 12 characters.")
    raise SystemExit

if password != confirm:
    print("Passwords do not match.")
    raise SystemExit

conn = get_db_connection()
cursor = conn.cursor()

try:
    hashed_password = generate_password_hash(password)

    cursor.execute(
        "UPDATE admins SET password = %s WHERE email = %s",
        (hashed_password, email)
    )

    conn.commit()

    if cursor.rowcount == 1:
        print("Admin password reset successful!")
    else:
        print("Admin account not found.")

finally:
    cursor.close()
    conn.close()