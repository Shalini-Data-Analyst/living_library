# The Living Library — Academic Book & Study Resource Exchange Hub

A full-stack Django platform for postgraduate residents to list, lend, swap, and request academic books and study resources.

## Features
- Signup, login, logout, and editable profile avatar
- Django ORM book listings with owner-only edit/delete permissions
- Searchable and paginated catalog with availability indicators
- Borrow/inquiry requests and owner request management
- Form validation for ISBN, title, author, editions, copy count, status, and avatar uploads
- Django admin, demo data command, responsive Dark Academia interface
- SQLite locally; PostgreSQL-ready deployment configuration

## Quick start (Python 3.10+ recommended)
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/

Demo listings are public. Create an account to list books or request one. Run `python manage.py seed_demo` again to add missing demo entries without duplicating them.

## Git
```bash
git init
git add .
git commit -m "Initial Living Library application"
```

## Deploy (Render, Railway, or similar)
- Use Python 3.12 and install from `requirements.txt`.
- Build command: `python manage.py collectstatic --noinput && python manage.py migrate`
- Start command: `gunicorn book_exchange.wsgi:application`
- Set environment variables: `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS=your-domain.example`, `CSRF_TRUSTED_ORIGINS=https://your-domain.example`
- Set `DATABASE_URL` to a PostgreSQL connection string for persistent production data.
- Configure persistent media storage for uploaded avatars, and persistent database storage. Do not use ephemeral filesystem storage for production uploads.
- Create a superuser with `python manage.py createsuperuser`.

## Notes
This project includes a development SQLite database workflow. For a public production deployment, use PostgreSQL, HTTPS, a strong secret key, persistent media storage, and review the host's backup/security settings. Do not commit `.env` or production credentials.
