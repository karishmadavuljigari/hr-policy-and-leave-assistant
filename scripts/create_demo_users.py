
import secrets
from pathlib import Path

from app.services.database_service import get_database_connection
from app.services.password_service import hash_password

# These are the three fictional accounts used for our demonstration.
DEMO_USERS = {
    "EMP001": "employee",
    "MGR001": "manager",
    "HR001": "hr_admin",
}


def create_demo_users():
    """Generate demo passwords and store their Argon2 hashes."""

    generated_credentials = []

    with get_database_connection() as conn:
        for employee_id, expected_role in DEMO_USERS.items():

            # Confirm the employee exists, is active, and has the expected role.
            user = conn.execute(
                """
                SELECT e.employee_id, r.role
                FROM employees AS e
                JOIN user_roles AS r
                    ON r.user_id = e.employee_id
                WHERE e.employee_id = %s
                  AND e.is_active = TRUE;
                """,
                (employee_id,),
            ).fetchone()

            if user is None or user[1] != expected_role:
                raise RuntimeError(
                    f"Demo account validation failed for {employee_id}."
                )

            # Generate a separate random password for each account.
            password = secrets.token_urlsafe(18)

            # Convert the password into an Argon2 hash.
            password_hash = hash_password(password)

            # Insert the hash or update the existing demo credential.
            conn.execute(
                """
                INSERT INTO user_credentials (employee_id, password_hash)
                VALUES (%s, %s)
                ON CONFLICT (employee_id)
                DO UPDATE SET
                    password_hash = EXCLUDED.password_hash,
                    updated_at = NOW();
                """,
                (employee_id, password_hash),
            )

            generated_credentials.append(
                (employee_id, expected_role, password)
            )

    # Save the demo passwords locally, after the database transaction succeeds.
    output_path = Path("docs/demo_credentials.txt")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        file.write("HR Policy Assistant - Local Demo Credentials\n")
        file.write("Keep this file private. Do not upload it to GitHub.\n\n")

        for employee_id, role, password in generated_credentials:
            file.write(f"Employee ID: {employee_id}\n")
            file.write(f"Role: {role}\n")
            file.write(f"Password: {password}\n\n")

    print("Demo accounts created successfully.")
    print("Accounts configured:", len(generated_credentials))
    print("Password hashes stored using Argon2.")
    print("Local credentials saved to:", output_path)


if __name__ == "__main__":
    create_demo_users()
