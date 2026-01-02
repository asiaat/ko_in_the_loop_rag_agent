# Dockerization Plan for RAG Agent

I will dockerize the agent application and its PostgreSQL database (with `pgvector`) using Docker Compose.

## Architecture

```mermaid
graph TD
    Client[Frontend/User] --> Agent[Agent Container: Python/FastAPI]
    Agent --> DB[Postgres Container: pgvector/pgvector:pg16]
    DB --- Vol[(Postgres Data Volume)]
    Agent --- Env[.env File]
```

## Proposed Changes

### 1. `agent/Dockerfile`
A multi-stage build or a simple `uv` based build to keep the image slim.
- Base: `python:3.11-slim` or similar.
- Install `uv` for fast dependency management.
- Copy `pyproject.toml` and `uv.lock`.
- Install dependencies.
- Copy application code.

### 2. `docker-compose.yml`
- **Service: db**
  - Image: `pgvector/pgvector:pg16`
  - Environment: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`.
  - Volumes: 
    - `./agent/sql/schema.sql:/docker-entrypoint-initdb.d/init.sql`: Automatically initializes the schema on first start.
    - `postgres_data:/var/lib/postgresql/data`: Persistence.
- **Service: agent**
  - Build: `./agent`
  - Environment: Loaded from `.env`.
  - Depends on: `db`.

### 3. `.dockerignore`
Exclude `__pycache__`, `.venv`, and local environment files to keep the build context clean.

---

Does this plan look good to you? If so, I will switch to **Code** mode to implement it.
