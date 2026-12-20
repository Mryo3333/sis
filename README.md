# sis

Cloud Campus Student Information System built with Django.

## Run locally

```powershell
python manage.py runserver 127.0.0.1:8000
```

Open http://localhost:8000/.

## Run with Docker

```powershell
docker compose up --build
```

The web application runs on port 8000 and PostgreSQL data is persisted in
the `postgres_data` Docker volume.

## Deploy to Render

Deploy this repository as a **Web Service**, not a Static Site. Render can use
the included `render.yaml` blueprint to install dependencies, collect static
files, run migrations, and start Gunicorn.

The Render service must have:

- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- Release command: `python manage.py migrate --noinput`
- Start command: `python manage.py bootstrap_admin && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 1`

Set `ADMIN_USERNAME`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD` in Render. The
startup command creates or updates the approved administrator automatically,
so a paid Render Shell is not required.

If the generated Render URL is not `https://sis-k22y.onrender.com`, update
`ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` in the Render environment variables
to match the actual hostname before deploying.

## Reset old test data

To remove test users and school records from a production database while
preserving Django superusers, run:

```powershell
$env:DB_ENGINE='django.db.backends.postgresql'
$env:DB_HOST='<external-database-url>'
python manage.py reset_production_data --confirm
```

Use the database's **External Database URL** from Render's Connect menu. The
command removes domain data and non-superuser accounts, preserves superusers,
and clears old sessions. It is intentionally blocked unless `--confirm` is
provided.

## Add a teacher account

The administrator creates teacher accounts from the application dashboard:

1. Log in to the website with the administrator account.
2. Open **Manage Teachers**.
3. Enter the teacher ID, name, department, username, and a strong password.
4. Submit **Add Teacher**.

The teacher can then log in at `/login/` with the username and password created
by the administrator. The account is assigned the `Teacher` role and receives
the teacher dashboard and teacher permissions. An existing teacher account
can be updated from the same page; leave the password blank to keep its current
password.
