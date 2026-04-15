# TaskMaster Pro

SaaS-ready task management microservice MVP built with **FastAPI**, **SQLAlchemy**, and **SQLite**.

## Architecture

```
app/
├── domain/           # Entities & repository interfaces (zero dependencies)
├── application/      # Use cases & DTOs
├── infrastructure/   # SQLAlchemy models, DB connection, concrete repos
└── presentation/     # FastAPI routers
```

Follows **Clean Architecture** — dependencies always point inward.

## Quick Start

```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd taskmaster-pro

# 2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the server
uvicorn app.main:app --reload

# 5. Open docs
# http://127.0.0.1:8000/docs
```

## API Endpoints

| Method   | Path                    | Description       |
| -------- | ----------------------- | ----------------- |
| `GET`    | `/health`               | Health check      |
| `POST`   | `/api/v1/tasks/`        | Create a task     |
| `GET`    | `/api/v1/tasks/`        | List tasks        |
| `GET`    | `/api/v1/tasks/{id}`    | Get task by ID    |
| `PATCH`  | `/api/v1/tasks/{id}`    | Update a task     |
| `DELETE` | `/api/v1/tasks/{id}`    | Delete a task     |

### Filter by status

```
GET /api/v1/tasks/?status=pending
GET /api/v1/tasks/?status=completed
GET /api/v1/tasks/?status=in_progress
```

## Running Tests

```bash
pytest -v
```

## Prompts Used (Cursor AI)

1. **Setup & Rules** — "Generate rules for this project: use Clean Architecture, strong typing, and professional documentation standards."
2. **Data Modeling** — "Create a data model in SQLite using SQLAlchemy for a task app with fields: id, title, description, status (pending/in_progress/completed), creation date, and updated date."
3. **CRUD & Logic** — "Generate the API endpoints to manage tasks. Include data validation and global error handling. Also, create a function to filter tasks by status."

## Tech Stack

- **Python 3.11+**
- **FastAPI** — async web framework
- **SQLAlchemy 2.x** — ORM
- **SQLite** — zero-config database
- **Pydantic v2** — validation & serialization
- **Pytest + httpx** — testing
