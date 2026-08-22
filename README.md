# 🎨 Smart Building Painting Cost Estimator

A full-stack **SaaS construction management platform** for painting contractors to estimate costs, generate professional quotations, track project execution, and manage site operations — all from one unified dashboard.

Built with **FastAPI** (Python) + **React** (TypeScript) + **PostgreSQL**.

---

## 🏗️ Architecture Overview

```
smart-wall/
├── backend/               # FastAPI REST API (Python 3.11+)
│   ├── app/
│   │   ├── api/v1/        # Versioned API endpoints
│   │   ├── core/          # Config, database, security, exceptions
│   │   ├── models/        # SQLAlchemy ORM models
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   ├── repositories/  # Data access layer
│   │   └── services/      # Business logic layer
│   ├── alembic/           # Database migrations
│   ├── tests/             # Pytest test suite (148 tests)
│   └── requirements.txt
│
├── frontend/              # React + Vite + TypeScript
│   ├── src/
│   │   ├── components/    # Reusable UI components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API service layer
│   │   ├── types/         # TypeScript interfaces
│   │   ├── context/       # React context (Auth)
│   │   ├── routes/        # App routing
│   │   └── layouts/       # Layout components
│   └── package.json
│
└── README.md
```

---

## ✨ Features

### 📊 Estimation & Quotation
- **Area Calculator** — Compute paintable wall/ceiling areas with door & window deductions
- **Paint Calculator** — Calculate paint quantity requirements per room
- **Material Calculator** — Estimate material needs (primer, putty, sandpaper, etc.)
- **Labour Calculator** — Compute labour requirements by role and work type
- **Estimate Builder** — Combine all calculations into detailed project estimates
- **Quotation Generator** — Create professional quotations with PDF export
- **Quotation Workflow** — Draft → Sent → Accepted/Rejected/Revised lifecycle
- **Quotation Revision History** — Full audit trail of quotation changes

### 🏢 Customer & Property Management
- **Customer Management** — CRUD with contact details and project history
- **Building Management** — Buildings linked to customers
- **Room Management** — Rooms linked to buildings with full dimension tracking (walls, ceilings, doors, windows)

### 📋 Catalog System
- **Paint Catalog** — Manage paint brands, types, finishes, coverage rates, and pricing
- **Material Catalog** — Track construction materials with units and costs
- **Labour Roles** — Define worker roles (Painter, Helper, Supervisor, etc.)
- **Labour Work Types** — Define work categories (Interior, Exterior, etc.)
- **Labour Rates** — Rate cards linking roles to work types with pricing

### 🔨 Project Execution & Tracking
- **Project Management** — Create projects from accepted quotations
- **Construction Stages** — 7-stage pipeline: Planning → Site Prep → Priming → First Coat → Second Coat → Inspection → Completed
- **Stage Transitions** — Enforced sequential stage progression with validation
- **Progress Summary** — Real-time project completion tracking with percentage metrics
- **Project Materials** — Track material delivery and consumption per project
- **Project Labour** — Assign labour requirements with role/work-type/rate allocation
- **Project Expenses** — Record operational expenses (transport, equipment, scaffolding, waste disposal)
- **Project Workers** — Assign site workers/personnel to projects with role allocation

### 🔐 Authentication & Security
- **JWT Authentication** — Secure token-based auth with 24-hour expiration
- **Password Hashing** — Argon2 password hashing
- **User Registration** — Email-based signup with validation
- **Project Ownership** — Strict per-user data isolation (multi-tenant)
- **CORS Protection** — Configurable allowed origins

---

## 🚀 Quick Start

### Prerequisites

| Tool | Version |
|------|---------|
| **Python** | 3.11+ |
| **Node.js** | 18+ |
| **PostgreSQL** | 14+ |
| **npm** | 9+ |

### 1. Clone the Repository

```bash
git clone https://github.com/deepak-kn-aiet/smart-wall.git
cd smart-wall
```

### 2. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate          # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your PostgreSQL credentials:
#   DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/painting_estimator
#   JWT_SECRET_KEY=your-secure-secret-key
```

### 3. Database Setup

```bash
# Create the PostgreSQL database
createdb painting_estimator
# Or via psql:
# psql -c "CREATE DATABASE painting_estimator;"

# Run database migrations
.venv/bin/alembic upgrade head
```

### 4. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Default .env points to http://127.0.0.1:8000/api/v1
```

### 5. Run the Application

**Terminal 1 — Backend:**
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

**Open the app:** [http://localhost:5173](http://localhost:5173)

---

## 🧪 Running Tests

### Backend Tests (148 tests)

```bash
cd backend
source .venv/bin/activate
pytest
```

Tests use an in-memory SQLite database — no PostgreSQL required for testing.

### Frontend Build Verification

```bash
cd frontend
npm run build
```

---

## 📡 API Documentation

Once the backend is running, interactive API docs are available at:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### API Endpoint Summary

| Domain | Endpoints | Description |
|--------|-----------|-------------|
| **Auth** | `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me` | User registration, login, profile |
| **Customers** | `GET/POST/PUT/DELETE /api/v1/customers` | Customer management |
| **Buildings** | `GET/POST/PUT/DELETE /api/v1/buildings` | Building management |
| **Rooms** | `GET/POST/PUT/DELETE /api/v1/rooms` | Room management with dimensions |
| **Paints** | `GET/POST/PUT/DELETE /api/v1/paints` | Paint catalog |
| **Materials** | `GET/POST/PUT/DELETE /api/v1/materials` | Material catalog |
| **Labour** | `GET/POST/PUT/DELETE /api/v1/labour/roles`, `../work-types`, `../rates` | Labour catalog |
| **Estimates** | `GET/POST/PUT/DELETE /api/v1/estimates` | Cost estimates |
| **Quotations** | `GET/POST/PUT/DELETE /api/v1/quotations` | Quotation management |
| **Quotation Workflow** | `POST /api/v1/quotations/{id}/send`, `../accept`, `../reject`, `../revise` | Quotation lifecycle |
| **Quotation PDF** | `GET /api/v1/quotations/{id}/pdf` | PDF generation |
| **Projects** | `GET/POST/PUT/DELETE /api/v1/projects` | Project management |
| **Construction Stages** | `GET/POST /api/v1/projects/{id}/stages`, `../start`, `../complete` | Stage pipeline |
| **Progress** | `GET /api/v1/projects/{id}/progress` | Progress summary |
| **Project Materials** | `GET/POST/PUT/DELETE /api/v1/projects/{id}/materials` | Material tracking |
| **Project Labour** | `GET/POST/PUT/DELETE /api/v1/projects/{id}/labour` | Labour allocation |
| **Project Expenses** | `GET/POST/PUT/DELETE /api/v1/projects/{id}/expenses` | Expense recording |
| **Project Workers** | `GET/POST/PUT/DELETE /api/v1/projects/{id}/workers` | Worker assignment |
| **Calculations** | `POST /api/v1/calculations/area`, `../paint`, `../material`, `../labour`, `../estimate` | Calculators |

---

## ⚙️ Environment Variables

### Backend (`backend/.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_NAME` | Smart Building Painting Cost Estimator | Application name |
| `APP_ENV` | development | Environment mode |
| `DEBUG` | True | Debug mode |
| `DATABASE_URL` | postgresql+asyncpg://postgres:postgres@localhost:5432/painting_estimator | PostgreSQL connection string |
| `JWT_SECRET_KEY` | *(change in production)* | JWT signing secret |
| `JWT_ALGORITHM` | HS256 | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 1440 | Token TTL (24 hours) |
| `CORS_ORIGINS` | http://localhost:3000,http://localhost:5173 | Allowed CORS origins |
| `COMPANY_NAME` | Smart Building Painting Solutions Pvt Ltd | PDF quotation header |
| `COMPANY_ADDRESS` | 123 Painter Avenue, Tech City | PDF quotation address |
| `COMPANY_PHONE` | +91 98765 43210 | PDF quotation phone |
| `COMPANY_EMAIL` | info@smartpainter.com | PDF quotation email |
| `COMPANY_WEBSITE` | www.smartpainter.com | PDF quotation website |

### Frontend (`frontend/.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_BASE_URL` | http://127.0.0.1:8000/api/v1 | Backend API base URL |

---

## 🛠️ Tech Stack

### Backend
- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) 0.110+
- **ORM**: [SQLAlchemy](https://www.sqlalchemy.org/) 2.0+ (async)
- **Database**: [PostgreSQL](https://www.postgresql.org/) 14+ with [asyncpg](https://github.com/MagicStack/asyncpg)
- **Migrations**: [Alembic](https://alembic.sqlalchemy.org/)
- **Auth**: JWT via [PyJWT](https://pyjwt.readthedocs.io/) + [Argon2](https://argon2-cffi.readthedocs.io/)
- **Validation**: [Pydantic](https://docs.pydantic.dev/) v2
- **PDF Generation**: [ReportLab](https://www.reportlab.com/)
- **Testing**: [Pytest](https://pytest.org/) + [HTTPX](https://www.python-httpx.org/)

### Frontend
- **Framework**: [React](https://react.dev/) 19
- **Build Tool**: [Vite](https://vite.dev/) 8
- **Language**: [TypeScript](https://www.typescriptlang.org/) 5.8+
- **HTTP Client**: [Axios](https://axios-http.com/)
- **Routing**: [React Router](https://reactrouter.com/) v7
- **Icons**: [Lucide React](https://lucide.dev/)
- **3D Landing**: [Spline](https://spline.design/)
- **Styling**: CSS with modern design system (glassmorphism, dark mode)

---

## 📂 Database Schema

```mermaid
erDiagram
    users ||--o{ customers : "owns"
    users ||--o{ projects : "owns"
    customers ||--o{ buildings : "has"
    buildings ||--o{ rooms : "contains"
    users ||--o{ estimates : "creates"
    users ||--o{ quotations : "creates"
    projects ||--o{ construction_stages : "has"
    projects ||--o{ project_materials : "tracks"
    projects ||--o{ project_labours : "allocates"
    projects ||--o{ project_expenses : "records"
    projects ||--o{ project_workers : "assigns"
    project_workers }o--|| labour_roles : "role"
```

---

## 📜 License

This project is for educational and demonstration purposes.

---

## 👤 Author

**Deepak K N**  
Built as a comprehensive construction management SaaS platform.
