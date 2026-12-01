# Secure Digital Communication Platform

**Secure Digital Communication Platform for Public Institutions (SecureGovComms)**

A secure web-based communication platform designed to facilitate confidential messaging, secure file sharing, account management, organizational permissions, and administrative operations within public institutions.

The platform consists of a React frontend and a Django REST Framework backend, supported by a Supabase PostgreSQL database and WebSocket services for real-time communication.

## Project Structure

The Secure Digital Communication Platform is organised into two main components: the backend and the frontend. Each component is maintained in its own directory to ensure modularity, maintainability and separation of responsibilities.

```text
Secure-Digital-Communication-Platform-Backend/
│
├── backend/
│   │
│   ├── config/                 # Django project configuration
│   ├── users/                  # User registration and authentication
│   ├── messaging/              # Messaging and conversations
│   ├── files/                  # Secure file management
│   ├── security/               # Security and access control
│   ├── notifications/          # Notification management
│   │
│   ├── manage.py               # Django management utility
│   ├── requirements.txt        # Python dependencies
│   └── .env.example             # Environment configuration template
│
├── frontend/
│   │
│   ├── public/                 # Static public assets
│   ├── src/
│   │   ├── assets/             # Images, icons and other assets
│   │   ├── components/         # Reusable UI components
│   │   ├── pages/              # Application pages
│   │   ├── services/           # API and backend communication
│   │   ├── contexts/            # React context and state management
│   │   ├── hooks/              # Custom React hooks
│   │   ├── layouts/             # Application layouts
│   │   ├── utils/               # Helper functions
│   │   ├── App.jsx              # Main application component
│   │   └── main.jsx             # Frontend entry point
│   │
│   ├── index.html               # Main HTML document
│   ├── package.json             # Node.js dependencies and scripts
│   └── vite.config.js           # Vite documentation
│
└── README.md                    # Main project documentation
```

### Directory Description

| Directory/File | Responsibility |
|---|---|
| `backend/config/` | Django settings, URLs and application configuration. |
| `backend/users/` | User accounts and authentication. |
| `backend/messaging/` | Conversations, messages and WebSocket communication. |
| `backend/files/` | File uploads, storage and sharing operations. |
| `backend/security/` | Security policies and access control. |
| `backend/notifications/` | User notifications and preferences. |
| `frontend/src/components/` | Reusable interface components. |
| `frontend/src/pages/` | Application screens and pages. |
| `frontend/src/services/` | API integration and communication with the backend. |
| `frontend/src/contexts/` | Shared application state. |
| `frontend/src/layouts/` | Application page layouts. |
| `frontend/src/utils/` | Reusable utility functions. |

*Note: The directory tree illustrates the intended organisation. Verify each folder and filename against the actual repository before treating it as the definitive implementation structure.*

## Technology Stack

### Frontend

- React 19 – User interface development.
- Vite 8 – Frontend development and build tool.
- Material UI – User interface components.
- Emotion – CSS styling.
- Recharts – Data visualization.

### Backend

- Python – Backend programming language.
- Django 6.1 – Backend web framework.
- Django REST Framework – RESTful API development.
- Django Channels – WebSocket communication.
- Simple JWT – Token-based authentication.
- Django Session Authentication – Session-based authentication.
- Django Allauth – Account and OAuth authentication.
- Supabase PostgreSQL – Managed PostgreSQL database.
- Redis – Optional channel layer for WebSocket communication.

## System Requirements

### Hardware Requirements

- Computer with a modern multi-core processor.
- Minimum 4 GB RAM.
- Sufficient storage for the application and database.
- Stable internet or local network connection.

### Software Requirements

- Windows, Linux, or macOS.
- Python version supported by Django 6.1.
- Node.js version supported by Vite 8.
- npm.
- A Supabase project for hosted PostgreSQL, or SQLite for local development.
- Redis (optional for local single-process development).
- Visual Studio Code or another suitable code editor.
- Modern web browser.

## Installation and Setup

The frontend and backend must be configured and started separately.

### 1. Backend Setup

Navigate to the backend directory:

```powershell
cd backend
```

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```powershell
python -m pip install -r requirements.txt
```

Create your environment configuration file:

```powershell
Copy-Item .env.example .env
```

Configure the environment variables in `.env`, including:

- `DJANGO_SECRET_KEY`
- `FACE_ENCRYPTION_KEY`
- `DATABASE_URL` (the PostgreSQL connection URI from Supabase Project Settings → Database)

When `DATABASE_URL` is set, Django connects to Supabase PostgreSQL using SSL. Without
that URL, it uses the local SQLite database at `backend/db.sqlite3`; set
`USE_SQLITE=true` to force SQLite even when a Supabase URL is present. A configured
Supabase connection is not silently replaced with SQLite if it is unavailable.
SQLite and Supabase are separate databases: `python manage.py migrate` creates the
schema, but does not copy existing SQLite records into Supabase. Back up and migrate
existing data separately before switching production traffic.

Generate a Fernet encryption key using:

```powershell
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Keep all secrets private. Preserve existing encryption keys when redeploying because replacing them may make previously encrypted data inaccessible.

Apply database migrations:

```powershell
python manage.py migrate
```

Check the Django configuration:

```powershell
python manage.py check
```

Start the backend development server:

```powershell
python manage.py runserver 127.0.0.1:8000
```

Backend API:

`http://127.0.0.1:8000/`

Django administration:

`http://127.0.0.1:8000/admin/`

### 2. Frontend Setup

Open another terminal and navigate to the frontend directory:

```powershell
cd frontend
```

Install the required dependencies:

```powershell
npm install
```

Start the frontend development server:

```powershell
npm run dev
```

Open the URL provided by Vite, normally:

`http://localhost:5173`

The Vite development server proxies the following requests to the backend:

- `/api`
- `/accounts`
- `/static`
- `/media`
- `/ws`

Ensure that the Django backend is running before testing API-backed frontend functionality.

## System Modules and API Endpoints

The backend provides the following API areas:

| Module | Endpoint | Description |
|---|---|---|
| Authentication | `/api/auth/` | Account registration, login and security workflows. |
| Administration | `/api/admin/` | Administrative operations. |
| Messaging | `/api/messaging/` | Conversations and messages. |
| Notifications | `/api/notifications/` | Notification inbox and preferences. |
| File Management | `/api/files/` | File operations and sharing. |
| Audit Management | `/api/audit/` | Audit records and security reporting. |
| OAuth Authentication | `/accounts/` | Django Allauth authentication routes. |

### Real-Time Communication

Django Channels provides WebSocket communication for real-time messaging.

WebSocket routes are configured through `messaging.routing` and served through the ASGI application.

Redis can be configured as the channel layer when running multiple application processes.

### Notification Management

The notification API supports:

- `GET /api/notifications/` – Retrieve notifications.
- `POST /api/notifications/read/` – Mark notifications as read.
- `GET /api/notifications/preferences/` – Retrieve notification preferences.
- `PATCH /api/notifications/preferences/` – Update notification preferences.

Security notifications remain enabled even when message and account approval notifications are disabled.

### Classification and Official Records

Messages and shared files may be classified as Public, Restricted or Confidential.
User clearance maps to the existing `LOW`, `MEDIUM` and `HIGH` values respectively.
The API hides content above the requesting user's clearance and checks clearance
before message reads, attachments, file downloads and shares. Restricted and
Confidential messages must use end-to-end encryption; unencrypted attachments are
not accepted on those messages. Classified files cannot be shared with open links.

An encrypted message can be marked as an official record. The archive keeps a
ciphertext snapshot and metadata in a chained HMAC integrity log; it does not store
the message plaintext. Administrators and department heads can inspect the archive
at `GET /api/messaging/records/`. The endpoint verifies the chain and returns up to
1,000 records. The assignment card does not provide a concrete records-retention
schedule, so the application does not automatically delete archived records; the
records authority must approve and configure retention before production use.
Protect and preserve `DJANGO_SECRET_KEY`, which is used to verify the archive chain.

### Encryption Device Revocation

Each registered browser encryption identity has its own public-key fingerprint.
Users can revoke an identity from Settings → Encryption devices, or through
`DELETE /api/auth/encryption/keys/<key_id>/revoke/`. New encrypted messages are
wrapped only for active device keys, so a revoked device cannot decrypt messages
sent after revocation. Revocation does not erase plaintext or keys already held by
that device.

## Testing

### Backend Testing

Run the Django test suite from the backend directory:

```powershell
python manage.py test
```

### Frontend Testing

The frontend currently provides the following scripts:

```powershell
npm run lint
npm run build
npm run preview
```

There is currently no frontend test script configured in `package.json`.

## Production Deployment

Before deploying the platform:

1. Set `DJANGO_DEBUG=false`.
2. Configure a strong Django secret key.
3. Provide a valid encryption key.
4. Configure the Supabase PostgreSQL `DATABASE_URL` and keep SSL enabled.
5. Configure allowed hosts and HTTPS origins.
6. Configure email services where required.
7. Configure Redis for multi-process WebSocket deployments.
8. Build the frontend using `npm run build`.
9. Serve the frontend production bundle using an appropriate web server.
10. Configure API, authentication, media and WebSocket routing to the backend.
11. Run the backend through a production ASGI server.
12. Configure TLS to protect network communication.

Do not use Django's development server or Vite's development server as production servers.

## Security Considerations

Security is a fundamental consideration in the development of this platform.

The system includes authentication, organizational permissions, account security workflows, file operations and audit endpoints.

Environment secrets and database credentials must never be committed to the repository.

Encryption keys must be securely managed and preserved across deployments.

Production deployments should use HTTPS, secure cookie settings, appropriate access controls and properly configured server infrastructure.

## Project Information

| Field | Details |
|---|---|
| Project Name | Secure Digital Communication Platform |
| Short Name | SecureGovComms |
| Project Domain | Security |
| Project Type | Web-Based Application |
| Frontend | React 19 |
| Backend | Django REST Framework |
| Database | Supabase PostgreSQL |
| Communication | REST API and WebSockets |
| Academic Programme | Computer Science |

## License
This project is developed as an mini-project. Licensing and distribution terms should be established by the project owner.