# Smart Building Painting Cost Estimator - Backend

## Purpose
Backend service for the **Smart Building Painting Cost Estimator** platform. Handles cost estimation calculations, surface & room dimensions, materials, labour, paint products, customers, and building specifications.

## Current Development Phase
**Step 1 — FastAPI Project Foundation**

## Technology Stack
- **Python**: 3.12+
- **Framework**: FastAPI
- **ASGI Server**: Uvicorn
- **Validation & Settings**: Pydantic v2 & Pydantic Settings
- **Testing**: Pytest & FastAPI TestClient (HTTPX)

## Project Structure
```text
backend/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── router.py
│   │
│   ├── models/
│   │   └── __init__.py
│   │
│   ├── schemas/
│   │   └── __init__.py
│   │
│   ├── services/
│   │   └── __init__.py
│   │
│   ├── repositories/
│   │   └── __init__.py
│   │
│   └── calculators/
│       └── __init__.py
│
├── tests/
│   ├── __init__.py
│   └── test_health.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup Instructions

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create and activate a Python virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create environment configuration file from template:
   ```bash
   cp .env.example .env
   ```

## Running the Server

Start the Uvicorn development server:
```bash
uvicorn app.main:app --reload
```

By default, the server runs at: `http://127.0.0.1:8000`

## Health Endpoint

Check server health status:
- **URL**: `http://127.0.0.1:8000/health`
- **Method**: `GET`
- **Expected Response**:
  ```json
  {
    "status": "healthy"
  }
  ```

## FastAPI Documentation

Interactive OpenAPI documentation pages are available when the server is running:
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## Testing

Run tests with `pytest`:
```bash
pytest
```
