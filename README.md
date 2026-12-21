# Django Book Store

## Setup

Set `DJANGO_SECRET_KEY` in your environment before starting the application.
For local development in PowerShell:

```powershell
$env:DJANGO_SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(50))"
python manage.py runserver
```

The local SQLite database and SQL seed script are excluded from version control.
