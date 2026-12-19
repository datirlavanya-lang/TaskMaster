# TaskMaster

TaskMaster is a Django task manager with a responsive dark-themed interface and a token-authenticated REST API. It supports task notes, due dates, priorities, completion tracking, search, filtering, and sorting.

## Features

- Create, edit, complete, and delete tasks in the web interface or REST API.
- Register users and authenticate with token-based login/logout endpoints.
- Keep each user's tasks private in both the API and web interface.
- Link tasks to their owners with a foreign key. A compound owner/creation-time index supports newest-first task lists, and a database check constraint restricts valid priority values.
- Use SQLite by default, or configure PostgreSQL through environment variables.
- Run automated API tests for CRUD, validation, authentication, and access isolation.

## Setup

From the repository directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py test
python manage.py createsuperuser
python manage.py runserver
```

By default, SQLite stores data in `db.sqlite3` in the repository directory. The web task interface is available at `http://127.0.0.1:8000/`; sign in at `/accounts/login/`.

## PostgreSQL

The PostgreSQL adapter is included in `requirements.txt`. Set these variables before running migrations or starting the server:

```powershell
$env:DB_ENGINE = "postgresql"
$env:POSTGRES_DB = "taskmaster"
$env:POSTGRES_USER = "postgres"
$env:POSTGRES_PASSWORD = "your-local-password"
$env:POSTGRES_HOST = "127.0.0.1"
$env:POSTGRES_PORT = "5432"
python manage.py migrate
```

For deployment, set a private `DJANGO_SECRET_KEY`, use `DJANGO_DEBUG=0`, and configure `DJANGO_ALLOWED_HOSTS`. Tasks created before user ownership was added remain unassigned and are not exposed to users; assign them deliberately through the admin if they should be retained.

## REST API

Registration and login are public. Task endpoints and logout require a token in the `Authorization` header:

```http
Authorization: Token <token>
```

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/auth/register/` | Create an account and return its token |
| `POST` | `/api/auth/login/` | Authenticate and return the account token |
| `POST` | `/api/auth/logout/` | Revoke the current token |
| `GET`, `POST` | `/api/tasks/` | List the current user's tasks or create one |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/tasks/{id}/` | Retrieve, update, or delete an owned task |

Example registration request:

```json
{
  "username": "sam",
  "email": "sam@example.com",
  "password": "a-strong-password"
}
```

Registration returns `201 Created` with a token and public user details. Invalid input returns `400`; unauthenticated task access returns `401`; another user's task appears as `404`.

## Author

Developed by Lavanya Datir.

- GitHub: https://github.com/datirlavanya-lang
- LinkedIn: https://linkedin.com/in/lavanya-datir-371742353
- Email: datirlavanya@gmail.com
