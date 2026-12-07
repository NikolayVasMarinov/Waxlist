import os
import subprocess
import sys


def run(*command):
    subprocess.run(command, check=True)


# Ensure the admin credentials are configured
required_variables = [
    "DJANGO_SUPERUSER_USERNAME",
    "DJANGO_SUPERUSER_EMAIL",
    "DJANGO_SUPERUSER_PASSWORD",
]

missing = [
    variable
    for variable in required_variables
    if not os.environ.get(variable)
]

if missing:
    raise SystemExit(
        f"Missing required environment variables: {', '.join(missing)}"
    )


# Apply database migrations
print("Applying database migrations...")
run(sys.executable, "manage.py", "migrate", "--noinput")


# Check whether the admin already exists
check_code = """
import os
from django.contrib.auth import get_user_model

User = get_user_model()
username = os.environ["DJANGO_SUPERUSER_USERNAME"]

user = User.objects.filter(username=username).first()

if user is None:
    print("MISSING")
elif user.is_superuser:
    print("EXISTS")
else:
    print("CONFLICT")
"""

result = subprocess.run(
    [
        sys.executable,
        "manage.py",
        "shell",
        "-c",
        check_code,
    ],
    check=True,
    capture_output=True,
    text=True,
)

status = result.stdout.strip().splitlines()[-1]


# Create admin only when necessary
if status == "MISSING":
    print("Creating admin account...")
    run(
        sys.executable,
        "manage.py",
        "createsuperuser",
        "--noinput",
    )

elif status == "EXISTS":
    print("Admin account already exists. Skipping creation.")

else:
    raise SystemExit(
        "The configured admin username belongs to a non-superuser account."
    )

#Start Celery worker with embedded Beat
print("Starting Celery worker and Beat...")

subprocess.Popen([
    sys.executable,
    "-m", "celery",
    "-A", "waxlist",
    "worker",
    "-B",
    "--loglevel=INFO",
    "--concurrency=1",
    "--pool=solo",
])

# Start Gunicorn
print("Starting Gunicorn...")

port = os.environ.get("PORT", "8000")

os.execvp(
    "gunicorn",
    [
        "gunicorn",
        "waxlist.wsgi:application",
        "--bind",
        f"0.0.0.0:{port}",
        "--workers",
        "1",
        "--threads",
        "2",
        "--timeout",
        "120",
    ],
)