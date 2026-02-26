# Mpox Brazil Reporter API

A production-ready FastAPI application with cron job support via `schedule` for data extraction.

## Features

- **FastAPI**: High performance asynchronous web framework.
- **Pydantic Settings**: Configuration management using `.env`.
- **APScheduler & Schedule**: Examples of cron jobs to extract data daily.
- **Project Structure**: Scalable, layered architecture (core, api, schemas, models, services).

## Setup

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies (e.g., for development):
   ```bash
   pip install -r requirements/dev.txt
   ```

3. Configure environment variables:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` as needed.

## Running the API

You can run the application in a few different ways:

### 1. Using Make
```bash
make run
```

### 2. Using Uvicorn directly
```bash
uvicorn src.main:app --reload
```

### 3. Using Docker
```bash
make docker-build
make docker-run
```

The API will be available at `http://127.0.0.1:8000`.
- Swagger UI (Docs): `http://127.0.0.1:8000/docs`
- Redoc: `http://127.0.0.1:8000/redoc`
- Health check: `http://127.0.0.1:8000/api/v1/health`

## Running Cron Jobs

A simple cron job runner using the `schedule` library is provided in the `scripts/` directory.

To run it via make:
```bash
make run-cron
```

This will run extraction jobs periodically. You can adjust the scheduling frequency inside `scripts/scheduler.py` and the extraction logic inside `scripts/extract_data.py`.
