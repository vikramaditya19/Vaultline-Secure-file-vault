# Deployment

## Local

Follow the [README](../README.md). The backend creates its tables and the `uploads/` folder on first start. Vite forwards `/api` to port 8000.

## Configuration

Set these as environment variables or in `backend-integration/.env` (see `.env.example`).

| Variable | Default | Production |
|---|---|---|
| `ENVIRONMENT` | `development` | `production` |
| `SECRET_KEY` | built-in development value | unique, 32+ characters. Startup fails otherwise |
| `DATABASE_URL` | SQLite file `vaultline.db` | `postgresql+psycopg://user:password@host/database` |
| `UPLOAD_DIR` | `backend-integration/uploads` | durable, backed-up storage |
| `MAX_FILE_SIZE` | 104857600 | match the proxy limit |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 1440 | shorter |
| `CORS_ORIGINS` | localhost addresses | the deployed frontend only |
| `AUTH_RATE_LIMIT` | 10 per minute per address and email | tune |
| `AUTH_RATE_LIMIT_PER_ADDRESS` | 60 per minute | tune |

The frontend reads `VITE_API_BASE_URL` at build time (default `/api`).

## Database changes

A new database needs nothing: the app creates missing tables at startup.

An existing SQLite database from the mid-semester version also works, because this release only adds a table.

For a database managed with Alembic:

```powershell
cd backend-integration; alembic upgrade head
```

Pick one method per database. Alembic cannot create tables the app already made.

## The Vercel site

[vaultline-secure-file-vault.vercel.app](https://vaultline-secure-file-vault.vercel.app) is built from `main` using `vercel.json`. It serves the front end, so the homepage and `/demo` work.

The API is not reachable there: `/api` returns "Page not found", so accounts work only on a local run. Hosting it needs a persistent database and file storage, because the defaults write to local disk.

## Production outline

- Build with `npm run build` and serve `dist/` as static files.
- Put the API behind a reverse proxy on the same origin, with TLS.
- Start uvicorn with `--proxy-headers` and `--forwarded-allow-ips` so rate limits see real client addresses.
- Run one API process, or move rate limiting to a shared store first.
- Work through the [security checklist](SECURITY.md#before-any-public-deployment).
