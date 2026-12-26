# Task Management REST API

A backend REST API for managing personal tasks, built with **Python, FastAPI and PostgreSQL**. The project focuses on secure authentication, RESTful CRUD operations, relational database design, data validation and reproducible local deployment.

## Project Overview

The API is designed to allow users to register, log in and manage their own tasks. Each task can have a title, description, priority, status and due date. Protected endpoints use JWT authentication to ensure users can access only their own data.

## Features

- User registration and login
- Argon2 password hashing and JWT-based authentication
- Create, read, update and delete tasks
- Task priorities: low, medium and high
- Task statuses: pending, in progress and completed
- Optional task deadlines and descriptions
- Filtering and pagination
- User-specific task access
- Request validation and HTTP error handling
- Interactive API documentation with Swagger UI
- Database migrations with Alembic
- Automated testing with Pytest
- Docker Compose and GitHub Actions CI configuration

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Backend programming |
| FastAPI | REST API framework |
| PostgreSQL | Relational database |
| SQLAlchemy | ORM and database sessions |
| Alembic | Database migrations |
| Pydantic | Data validation and configuration |
| PyJWT / pwdlib | JWT authentication and password hashing |
| Uvicorn | ASGI application server |
| Pytest / HTTPX | API testing |
| Docker / Docker Compose | Containerization |
| GitHub Actions | Continuous integration |

## Architecture

```mermaid
flowchart TD
    A[Client / Swagger UI / Postman] --> B[FastAPI Routers]
    B --> C[Authentication and Task Logic]
    C --> D[SQLAlchemy ORM]
    D --> E[(PostgreSQL)]
    F[Alembic Migrations] --> E
```

## Project Structure

The following is the reference structure for the project:

```text
task-management-api/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── security.py
│   ├── dependencies.py
│   └── routers/
│       ├── __init__.py
│       ├── auth.py
│       └── tasks.py
├── tests/
│   ├── test_health.py
│   ├── test_auth.py
│   └── test_tasks.py
├── alembic/
├── .github/
│   └── workflows/
│       └── ci.yml
├── alembic.ini
├── .env.example
├── .gitignore
├── .dockerignore
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Database Design

```mermaid
erDiagram
    USERS ||--o{ TASKS : owns
    USERS {
        int id PK
        string email UK
        string hashed_password
        datetime created_at
    }
    TASKS {
        int id PK
        int user_id FK
        string title
        text description
        string status
        string priority
        date due_date
        datetime created_at
    }
```

Each user can own multiple tasks, while each task belongs to one user.

## Getting Started

### Prerequisites

- Python 3.10 or later (Python 3.12 recommended)
- PostgreSQL
- Git
- Docker and Docker Compose (optional for containerized setup)

### 1. Clone the repository

```bash
git clone https://github.com/vihanga-py/task-management-api.git
cd task-management-api
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Create a PostgreSQL database

Connect to PostgreSQL using an administrator account and run:

```sql
CREATE USER task_user WITH PASSWORD 'local_dev_password';
CREATE DATABASE task_db OWNER task_user;
```

These credentials are examples for local development only. Use your own password.

### 4. Configure environment variables

Copy the example configuration:

```bash
cp .env.example .env
```

Generate a secure JWT secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Update your local `.env`:

```dotenv
DATABASE_URL=postgresql+psycopg://task_user:local_dev_password@localhost:5432/task_db
SECRET_KEY=replace_with_generated_secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

| Variable | Description |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection string |
| `SECRET_KEY` | Secret used to sign and verify JWTs |
| `ALGORITHM` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime in minutes |

Never commit the actual `.env` file or real credentials to GitHub.

### 5. Apply migrations

```bash
alembic upgrade head
```

### 6. Start the API

```bash
uvicorn app.main:app --reload
```

| Service | URL |
| --- | --- |
| API | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| Health check | http://127.0.0.1:8000/health |

## API Endpoints

| Method | Endpoint | Authentication | Description |
| --- | --- | --- | --- |
| GET | `/health` | No | Application health check |
| POST | `/auth/register` | No | Register a new user |
| POST | `/auth/login` | No | Obtain a JWT access token |
| POST | `/tasks/` | Yes | Create a task |
| GET | `/tasks/` | Yes | List personal tasks |
| GET | `/tasks/{task_id}` | Yes | Retrieve a specific task |
| PATCH | `/tasks/{task_id}` | Yes | Update a task |
| DELETE | `/tasks/{task_id}` | Yes | Delete a task |

## Example API Requests

### Register a user

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"TestPassword123"}'
```

### Log in

The login endpoint accepts form-encoded credentials. Use the email address as the username.

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -d "username=test@example.com&password=TestPassword123"
```

Example response:

```json
{
  "access_token": "<your-access-token>",
  "token_type": "bearer"
}
```

### Create a task

```bash
curl -X POST http://127.0.0.1:8000/tasks/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Learn FastAPI",
    "description": "Complete my backend project",
    "priority": "high",
    "status": "pending",
    "due_date": "2027-01-15"
  }'
```

### Filter and paginate tasks

```bash
curl "http://127.0.0.1:8000/tasks/?status=pending&priority=high&skip=0&limit=20" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Update a task

```bash
curl -X PATCH http://127.0.0.1:8000/tasks/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":"completed"}'
```

### Delete a task

```bash
curl -X DELETE http://127.0.0.1:8000/tasks/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

Alternatively, open Swagger UI, register a user, click **Authorize**, enter the email and password, and test the protected endpoints directly.

## Run with Docker

With the project's Dockerfile and Compose configuration in place, run:

```bash
docker compose up -d --wait db
docker compose run --rm api alembic upgrade head
docker compose up -d --build
docker compose ps
```

The API uses the database service name `db` rather than `localhost` inside Docker. To stop the services:

```bash
docker compose down
```

## Testing and CI

Run the available automated tests:

```bash
python -m pytest -v
```

Use a dedicated test database for database integration tests. Important test scenarios include successful registration, duplicate emails, invalid credentials, expired tokens, CRUD operations and rejection of cross-user task access.

The intended GitHub Actions CI workflow installs dependencies, starts a PostgreSQL test database, applies migrations and runs Pytest on pushes and pull requests.

## Security

- Passwords are hashed rather than stored as plain text.
- JWT access tokens expire and are verified before accessing protected routes.
- Task queries are scoped to the authenticated user's ID.
- Database credentials and signing secrets are loaded from environment variables.
- Pydantic validates incoming request data.

## Project Status

The README describes the intended implementation for the Task Management API project. Verify that each listed feature, file and endpoint is implemented before presenting it as completed.