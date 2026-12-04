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

## Category, Product & Order Endpoints

- `GET /api/v1/categories` — List categories with linked product counts
- `GET /api/v1/categories/{category_id}` — Get category details
- `POST /api/v1/categories` — Admin: create a new category
- `PATCH /api/v1/categories/{category_id}` — Admin: update a category
- `DELETE /api/v1/categories/{category_id}` — Admin: delete a category
- `GET /api/v1/products` — List products with `search`, `category_id`, `category`, `min_price`, `max_price`, and `sort_by` filters
- `GET /api/v1/products/categories` — List distinct product categories
- `GET /api/v1/products/{product_id}` — Get product details
- `POST /api/v1/products` — Admin: create a product (`name`, `category`, `price`, `image`, `stock`)
- `POST /api/v1/products/upload-image` — Admin: upload a product image file
- `PATCH /api/v1/products/{product_id}` — Admin: update a product
- `DELETE /api/v1/products/{product_id}` — Admin: delete a product
- `POST /api/v1/orders/buy` — Authenticated user: buy a single product
- `POST /api/v1/orders` — Authenticated user: place a multi-item order
- `GET /api/v1/orders` — Authenticated user: list own orders
- `GET /api/v1/orders/{order_id}` — View order details
- `GET /api/v1/orders/admin/all` — Admin: list all orders
- `PATCH /api/v1/orders/admin/{order_id}/status` — Admin: update order status

## Run Tests

```powershell
.\venv\Scripts\python.exe -m pytest -v
```

## Run with Docker

Build and start the container (with persistent SQLite storage in a Docker volume):

```powershell
docker compose up --build -d
```

Useful Docker commands:

```powershell
# View logs
docker compose logs -f api

# Run the database seeder manually inside the container
docker compose exec api python -m app.core.seed

# Stop containers
docker compose down
```

## CI Pipeline (GitHub Actions)

CI workflow is configured in `.github/workflows/ci.yml`:

- **CI** (`.github/workflows/ci.yml`): Runs on every `push` and `pull_request` to `main` / `develop` — compiles Python sources, runs `pytest -v`, builds the Docker image, and smoke-tests `/health`.

