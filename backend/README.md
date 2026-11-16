# Secure Digital Communication Platform Backend

Django REST and WebSocket services for the Secure Digital Communication Platform. The backend provides account and security workflows, organization permissions, messaging, file operations, and audit endpoints.

## Stack

- Python and Django 6.1
- Django REST Framework
- MySQL
- Django Channels for WebSockets; Redis can be used as the channel layer
- Simple JWT and Django session authentication

## Requirements

- A Python version supported by Django 6.1
- MySQL Server and a database/user for this application
- Redis for multi-process or production WebSocket deployments (optional for local development)

## Local setup

Run these commands from the backend repository root, the directory containing `manage.py`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Create the MySQL database and user named in `.env`, or update `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` to match your local database. Set `DJANGO_SECRET_KEY` and `FACE_ENCRYPTION_KEY` in `.env`. A Fernet key can be generated with:

```powershell
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Keep `.env` and all generated secrets private. Preserve the same encryption key when restarting or redeploying an existing installation; replacing it may make data encrypted with the previous key unavailable. Configure email variables if you need email verification, password reset, or email-delivered codes. `REDIS_URL` may be left blank for local single-process development; use Redis when running multiple application processes.

Apply migrations and start the development server:

```powershell
python manage.py migrate
python manage.py check
python manage.py runserver 127.0.0.1:8000
```

The API root is available at `http://127.0.0.1:8000/`. Django admin is at `/admin/`.

## API areas

- `/api/auth/` - account, authentication, and security workflows
- `/api/admin/` - administrative endpoints
- `/api/messaging/` - conversations and messages
- `/api/notifications/` - notification inbox, read state, and user preferences
- `/api/files/` - file operations
- `/api/audit/` - audit and security reporting
- `/accounts/` - django-allauth routes, including configured OAuth routes

The notifications API supports `GET /api/notifications/`, `POST /api/notifications/read/`,
and `GET`/`PATCH /api/notifications/preferences/`. Preferences can disable message and
account approval notifications; security notifications remain enabled.

WebSocket routes are configured by `messaging.routing` and served through the ASGI application.
Conversation participants can use `DELETE /api/messaging/conversations/<id>/` to remove a
conversation from their own chat list; other participants retain access.

## Tests

Run the Django test suite from this directory:

```powershell
python manage.py test
```

## Deployment notes

The checked-in `.env.example` is for local setup, not a production configuration. Before deployment, set `DJANGO_DEBUG=false`, provide a strong `DJANGO_SECRET_KEY` and a valid `FACE_ENCRYPTION_KEY`, and configure allowed hosts, HTTPS origins, email, database credentials, and Redis as appropriate. Do not rely on development fallbacks or Django's development server for production. Serve the ASGI application with a production ASGI server and TLS-terminating infrastructure.
