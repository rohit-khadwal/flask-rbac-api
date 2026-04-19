# flask-rbac-api

A production-ready REST API built with Flask, featuring JWT authentication, Role-Based Access Control (RBAC), and Redis response caching.

## Stack

| Layer | Technology |
|-------|-----------|
| Framework | Flask 3.x |
| Auth | Flask-JWT-Extended (access + refresh tokens, blacklisting) |
| ORM | Flask-SQLAlchemy |
| Database | MySQL (SQLite for tests) |
| Cache | Redis |
| Server | Gunicorn |

## Architecture

```
flask-rbac-api/
├── app/
│   ├── __init__.py       # Application factory
│   ├── extensions.py     # db, jwt, redis singletons
│   ├── models.py         # User, Role (many-to-many)
│   ├── cache.py          # Redis cache decorator + invalidation
│   ├── rbac.py           # @require_role decorator
│   └── routes/
│       ├── auth.py       # /api/auth  — register, login, refresh, logout
│       ├── users.py      # /api/users — CRUD + role assignment
│       └── roles.py      # /api/roles — CRUD
├── config.py             # Config / TestingConfig
├── app.py                # Entry point
└── tests/
    └── test_auth.py
```

## API Endpoints

### Auth
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register` | — | Register new user |
| POST | `/api/auth/login` | — | Login, returns JWT pair |
| POST | `/api/auth/refresh` | refresh token | Rotate access token |
| DELETE | `/api/auth/logout` | access token | Blacklist JWT in Redis |

### Users
| Method | Endpoint | Role | Description |
|--------|----------|------|-------------|
| GET | `/api/users/` | admin, ops | List all users (cached) |
| GET | `/api/users/<id>` | any | Get user by ID (cached) |
| PATCH | `/api/users/<id>/activate` | admin | Toggle active status |
| POST | `/api/users/<id>/roles/<role_id>` | admin | Assign role |
| DELETE | `/api/users/<id>/roles/<role_id>` | admin | Revoke role |

### Roles
| Method | Endpoint | Role | Description |
|--------|----------|------|-------------|
| GET | `/api/roles/` | any | List roles (cached) |
| POST | `/api/roles/` | admin | Create role |
| DELETE | `/api/roles/<id>` | admin | Delete role |

## Caching Strategy

Read-heavy endpoints are cached in Redis with per-route TTLs. Write operations call `invalidate_cache()` with glob patterns to keep data consistent. This pattern reduced API response latency by ~40% under high-volume load.

## Quick Start

```bash
# 1. Clone and install
git clone https://github.com/rohit-khadwal/flask-rbac-api.git
cd flask-rbac-api
pip install -r requirements.txt

# 2. Configure environment
export DATABASE_URL="mysql+pymysql://user:pass@localhost/rbac_db"
export JWT_SECRET_KEY="your-secret"
export REDIS_HOST="localhost"

# 3. Run
python app.py

# 4. Run tests
pytest tests/
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | SQLite (tests) | SQLAlchemy connection string |
| `JWT_SECRET_KEY` | *(required)* | JWT signing key |
| `SECRET_KEY` | *(required)* | Flask secret key |
| `REDIS_HOST` | `localhost` | Redis hostname |
| `REDIS_PORT` | `6379` | Redis port |
| `REDIS_DB` | `0` | Redis database index |
