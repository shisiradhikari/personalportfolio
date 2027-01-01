# Portfolio website

Personal portfolio and blog with a private admin. Vue 3 frontend, FastAPI backend, MongoDB, all in Docker.

## Start

```bash
cp .env.example .env      # first time only, then fill it in
docker compose up -d --build
```

- Site: http://localhost:8080
- Admin: http://localhost:8080/admin (email and password from `.env`)

The first start adds the content from the design. After that, everything is edited in the admin.

## Change the password

`ADMIN_PASSWORD` in `.env` only matters on the very first start. To change it later:

```bash
docker compose exec backend python -m app.cli set-password you@example.com
```

## GitHub section

It appears on the About page once `GITHUB_USERNAME` and `GITHUB_TOKEN` are set in `.env`. Create a
token without any extra permissions, then run `docker compose up -d`. The cards show the
repositories pinned on the GitHub profile.

## Put it on the internet

1. Run it on a server behind an HTTPS proxy such as Caddy that forwards to `127.0.0.1:8080`.
2. Set `COOKIE_SECURE=true` in `.env` and run `docker compose up -d`.

## Deploy to Vercel

`vercel.json` deploys the frontend and the backend together in one project. In the project settings,
Root Directory must be empty and Framework Preset must be "Services". The database is MongoDB Atlas,
whose network access list must allow Vercel (`0.0.0.0/0`).

Set these environment variables in the project: `MONGODB_URI`, `JWT_SECRET`, `ADMIN_EMAIL`,
`ADMIN_PASSWORD`, and optionally `GITHUB_USERNAME` and `GITHUB_TOKEN`.

Images uploaded in the admin do not persist on Vercel, because its disk is temporary.

## Backup

```bash
docker compose exec -T mongodb sh -c 'mongodump --archive --gzip -u portfolio -p "$MONGO_INITDB_ROOT_PASSWORD"' > db.gz
docker compose exec -T backend tar -C /data/media -c . > media.tar
```

`docker compose down` keeps your data. `docker compose down -v` deletes it.

## Development

```bash
# Database for development and tests (kept in memory only)
docker compose -f docker-compose.test.yml up -d

# API on :8000
cd backend && uv sync
MONGODB_URI=mongodb://127.0.0.1:27018 JWT_SECRET=$(openssl rand -hex 32) \
  ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD=local-password \
  uv run uvicorn app.main:create_app --factory --reload

# Website on :5173, in a second terminal
cd frontend && npx pnpm@10 install && npx pnpm@10 dev
```

Checks: `uv run pytest`, `uv run ruff check .` in `backend`; `npx pnpm@10 test`, `npx pnpm@10 type-check` in `frontend`.
