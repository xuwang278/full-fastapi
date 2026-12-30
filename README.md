# Docker Compose

Set the application and database variables in `.env`, then run `docker compose up --build`.
The API container loads `.env` but connects to the Compose-managed PostgreSQL service
at `postgres:5432`, overriding `DATABASE_HOSTNAME` and `DATABASE_PORT` from `.env`.