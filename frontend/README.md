# Smart Building Painting Cost Estimator — Frontend

Frontend application for the Smart Building Painting Cost Estimator system.

## Technology Stack

- **React** (v19)
- **Vite** (v6)
- **TypeScript**
- **Tailwind CSS** (v4)
- **React Router** (v7)
- **Axios**

## Prerequisites

- Node.js (v18+)
- npm (v9+)

## Installation

```bash
cd frontend
npm install
```

## Environment Variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Environment Variable:
- `VITE_API_BASE_URL`: Base URL for the FastAPI backend API (Default: `http://127.0.0.1:8000/api/v1`)

## Development

Start the development server:

```bash
npm run dev
```

Build for production:

```bash
npm run build
```

Preview production build:

```bash
npm run preview
```
