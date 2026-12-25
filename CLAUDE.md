# Web Portfolio

Portfolio and blog for Shisir Adhikari, with a private admin. Design source: `Document/ui`. Architecture source: `Document/Backend.md`.

## Stack

- **Backend:** Python, FastAPI, Pydantic, PyMongo Async
- **Python environment and packages:** uv
- **Frontend:** Vue 3, TypeScript, Vite, Pinia, Tailwind 3, pnpm
- **Database:** MongoDB
- **Hosting:** Docker Compose (`web` nginx → `backend` → `mongodb`); only `web` has a public port; MongoDB is on `127.0.0.1:27019` for Compass

## Commands

- Run everything: `docker compose up -d --build` → http://localhost:8080
- Test database: `docker compose -f docker-compose.test.yml up -d` (port 27018)
- Backend, in `backend/`: `uv run pytest`, `uv run ruff check .`, `uv run ruff format .`
- Frontend, in `frontend/`: `npx pnpm@10 test`, `npx pnpm@10 type-check`, `npx pnpm@10 build`

## Conventions

- Manage Python dependencies with `uv add <package>` and run commands with `uv run <command>`. Do not use `pip install` directly.
- Define API request and response bodies as Pydantic models in `schemas/`.
- Endpoints stay thin; business rules live in `services/`, database queries in `repositories/`.
- Every admin endpoint goes on the router in `endpoints/admin.py`, which requires login for all of its routes.
- Frontend API calls live in `src/api/`, and `src/types/api.ts` mirrors the backend schemas.
- Use the colour tokens and component classes in `src/assets/main.css`; dark mode works through them.
- Posts are Markdown. Render them only through `src/utils/markdown.ts`, which sanitizes the output.
- The content security policy in `frontend/nginx/` blocks inline scripts and other origins.
- Run one backend process: rate limits and the GitHub cache are in memory.
- `seed/content.py` runs only on an empty database, so changing it does not change an existing site.
