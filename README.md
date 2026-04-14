## Deep GeneLens — DNA Analysis Web App

Full-stack DNA analysis app.

- **Backend**: FastAPI (Python), JWT auth, REST API
- **Database**: PostgreSQL
- **Frontend**: HTML + Tailwind CSS (CDN) + vanilla JS

### Folder structure

```text
DEEP-GENELENS/
  backend/
    app/
      __init__.py
      main.py
      core/
        config.py
        security.py
      db/
        base.py
        session.py
      models/
        user.py
        dna.py
      schemas/
        auth.py
        dna.py
      services/
        analysis.py
      api/
        deps.py
        routes/
          auth.py
          dna.py
    requirements.txt
  frontend/
    index.html
    login.html
    signup.html
    dashboard.html
    app.js
  db/
    schema.sql
  docker-compose.yml
  .env.example
```

### Features

- **User authentication**: signup + login (JWT bearer token)
- **DNA input**: paste text or upload a file (supports raw or FASTA)
- **Storage**: DNA sequences stored in PostgreSQL, per-user
- **Analysis REST API**: length, base counts, GC%, reverse complement, basic validation

---

## Setup (local, recommended for development)

### 1) Start PostgreSQL

Create a Postgres database and user (or use Docker below). Example using Docker:

```bash
docker run --name genelen-postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=genelen -p 5432:5432 -d postgres:16
```

### 2) Configure environment

Copy the example env file and edit it:

```bash
cp .env.example .env
```

### 3) Run the backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
export $(grep -v '^#' .env | xargs)
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be at:
- **Docs**: `http://localhost:8000/docs`
- **OpenAPI**: `http://localhost:8000/openapi.json`

### 4) Run the frontend

Open `frontend/index.html` in a browser, or serve it:

```bash
python3 -m http.server 5173 --directory frontend
```

Then visit `http://localhost:5173`.

---

## Setup (Docker Compose)

```bash
docker compose up --build
```

- Backend: `http://localhost:8000`
- Frontend: open `frontend/index.html` (served separately), or use the local server command above.

---

## Database schema

The canonical schema is in `db/schema.sql`. The backend will also create tables automatically on startup (for local/dev convenience).

---

## API overview

### Auth
- `POST /api/auth/signup` `{email, password}` → user
- `POST /api/auth/login` `{email, password}` → `{access_token, token_type}`

### DNA
- `POST /api/dna` (multipart) fields: `name` (optional), `sequence_text` (optional), `file` (optional)
- `GET /api/dna` list current user sequences
- `GET /api/dna/{id}` get one
- `GET /api/dna/{id}/analysis` compute analysis
- `POST /api/dna/{id}/predict` run prediction and store result (demo model)
- `GET /api/dna/{id}/predictions` list stored predictions

All `/api/dna*` routes require `Authorization: Bearer <token>`.

---

## Prediction disclaimer

The built-in predictor is a **toy, deterministic demo** (`toy-v1`) to keep the project fully working without external ML artifacts. Replace `backend/app/services/prediction.py` with a real model before any real-world use.

