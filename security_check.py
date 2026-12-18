from pathlib import Path
from app import app
from models import User
import subprocess


BASE_DIR = Path(__file__).resolve().parent

results = []


def check(name, passed):

    results.append(bool(passed))

    if passed:

        print(f"[PASS] {name}")

    else:

        print(f"[WARNING] {name}")


print("\n====================================")
print("      LifeLink Security Audit")
print("====================================\n")


# Secret key verification

secret_key = app.config.get("SECRET_KEY")

check(
    "Secret key configured",
    bool(secret_key)
)

check(
    "Secret key length",
    isinstance(secret_key, str)
    and len(secret_key) >= 32
)


# Session security

check(
    "HTTPOnly session cookies",
    app.config.get("SESSION_COOKIE_HTTPONLY")
)

check(
    "SameSite cookie protection",
    app.config.get("SESSION_COOKIE_SAMESITE")
    in ["Lax", "Strict"]
)


# Environment file

check(
    "Environment file exists",
    (BASE_DIR / ".env").is_file()
)


# Git ignore verification

gitignore_path = BASE_DIR / ".gitignore"

check(
    "Gitignore file exists",
    gitignore_path.is_file()
)

if gitignore_path.is_file():

    try:

        result = subprocess.run(
            [
                "git",
                "check-ignore",
                "--no-index",
                ".env",
                "instance/lifelink.db",
                "venv/placeholder"
            ],
            cwd=BASE_DIR,
            capture_output=True,
            text=True
        )

        ignored = result.stdout.splitlines()

        check(
            "Environment file ignored",
            ".env" in ignored
        )

        check(
            "Database file ignored",
            "instance/lifelink.db" in ignored
        )

        check(
            "Virtual environment ignored",
            "venv/placeholder" in ignored
        )

        tracked = subprocess.run(
            ["git", "ls-files"],
            cwd=BASE_DIR,
            capture_output=True,
            text=True
        )

        if tracked.returncode == 0:

            tracked_files = tracked.stdout.splitlines()

            sensitive_files = [
                file for file in tracked_files
                if file == ".env"
                or file.startswith("instance/")
                or file.startswith("venv/")
                or file.endswith(
                    (".db", ".sqlite", ".sqlite3")
                )
            ]

            check(
                "Sensitive files not tracked by Git",
                not sensitive_files
            )

        else:

            print(
                "[INFO] Git tracking could not be checked."
            )

    except FileNotFoundError:

        print("[INFO] Git is not available.")


# Password storage verification

with app.app_context():

    users = User.query.all()

    if users:

        recognized_hashes = all(
            isinstance(user.password, str)
            and user.password.startswith(
                ("scrypt:", "pbkdf2:")
            )
            for user in users
        )

        check(
            "User passwords use recognized hash formats",
            recognized_hashes
        )

    else:

        print("[INFO] No registered users to check.")


# Deployment reminders

print("\nDeployment reminders:")

print("- Disable Flask debug mode in production.")
print("- Use HTTPS for online deployment.")
print("- Enable Secure cookies when HTTPS is active.")
print("- Never upload the .env file.")
print("- Use fictional donor and patient information.")
print("- Add rate limiting before public use.")


# Final report

passed = sum(results)

total = len(results)

print("\n====================================")
print("         Security Audit Summary")
print("====================================")

print("Checks completed:", total)
print("Passed:", passed)
print("Warnings:", total - passed)

if passed == total:

    print("\nAll implemented checks passed.")

else:

    print("\nReview the warnings before deployment.")

print("\nThis is a basic configuration audit.")
print("It is not a complete security assessment.")