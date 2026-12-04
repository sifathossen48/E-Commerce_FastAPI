# E-Commerce FastAPI Project (Authentication API)

Modular FastAPI project structure with separate files for configuration, database, security, models, schemas, repositories, services, dependencies, and API endpoints. Currently implements **Authentication** only.

## Project Structure

```text
E-Commerce/
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
├── venv/
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── security.py
│   ├── models/
│   │   └── user.py
│   ├── schemas/
│   │   ├── auth.py
│   │   └── user.py
│   ├── repositories/
│   │   └── user_repository.py
│   ├── services/
│   │   └── auth_service.py
│   ├── dependencies/
│   │   └── auth.py
│   └── api/
│       └── v1/
│           ├── router.py
│           └── endpoints/
│               └── auth.py
└── tests/
    ├── conftest.py
    └── test_auth.py
```

## Setup & Run

Activate the virtual environment in PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Start the FastAPI server (any of these work from the project root):

```powershell
uvicorn app.main:app --reload
```

Or using the root entry point:

```powershell
uvicorn main:app --reload
# or
python main.py
```

Interactive Swagger docs will be available at `http://127.0.0.1:8000/docs`.
Browser Admin Panel will be available at `http://127.0.0.1:8000/admin` (default seeded admin from `.env`: `admin@ecommerce.com` / `Admin@123456`).

## Authentication Endpoints (`/api/v1/auth`)

- `POST /api/v1/auth/register` — Register a new user
- `POST /api/v1/auth/login` — Login with JSON email & password (returns access + refresh JWT tokens)
- `POST /api/v1/auth/token` — OAuth2 password form login (used by Swagger UI Authorize)
- `POST /api/v1/auth/refresh` — Exchange a refresh token for a new token pair
- `GET /api/v1/auth/me` — Get current authenticated user profile
- `PATCH /api/v1/auth/me` — Update current authenticated user profile
- `POST /api/v1/auth/change-password` — Change current user password
- `POST /api/v1/auth/send-otp` — Send OTP for `account_verification`, `two_factor`, or `password_reset`
- `POST /api/v1/auth/verify-otp` — Verify OTP for `account_verification`, `two_factor`, or `password_reset`
- `POST /api/v1/auth/2fa/enable` — Enable two-factor authentication
- `POST /api/v1/auth/2fa/disable` — Disable two-factor authentication
- `POST /api/v1/auth/forgot-password` — Request a 6-digit password-reset OTP
- `POST /api/v1/auth/reset-password` — Reset password using `reset_token`

## Run Tests

```powershell
.\venv\Scripts\python.exe -m pytest -v
```

