# Course Application Management System

A beginner-friendly Flask + PostgreSQL project demonstrating Docker multi-stage builds, Docker Compose, named volumes, and a user-defined bridge network.

## Requirements
- Docker Desktop installed and running
- Windows PowerShell, macOS Terminal, or Linux shell

## Run the project

1. Open a terminal in this project folder.
2. (Recommended) Copy `.env.example` to `.env` and change `DB_PASSWORD` to a strong password.
   - PowerShell: `Copy-Item .env.example .env`
   - macOS/Linux: `cp .env.example .env`
3. Build the Flask image and start both containers:

   `docker compose up -d --build`

4. Open the form: http://localhost:5000
5. Submit a sample application.
6. View saved applications: http://localhost:5000/applications

## Useful Docker commands

- `docker compose ps` — show running services
- `docker compose logs -f web` — follow Flask logs
- `docker compose logs -f db` — follow PostgreSQL logs
- `docker compose exec db psql -U courseuser -d coursedb` — open PostgreSQL shell
- `docker compose down` — stop and remove containers/network; named volume remains
- `docker compose down -v` — also deletes database volume and all saved applications
- `docker network inspect course-application-system_course-network` — inspect the network (Compose may prefix the project name)
- `docker volume ls` — list volumes

## Check database records

Run:

`docker compose exec db psql -U courseuser -d coursedb -c "SELECT id, student_name, email, course, created_at FROM applications ORDER BY id;"`

## How the Docker concepts work

- Multi-stage build: the `builder` stage installs dependencies; the `runtime` stage copies only the installed packages and app files.
- Compose: starts Flask (`web`) and PostgreSQL (`db`) together.
- Network: both services join `course-network`; Flask connects to PostgreSQL using hostname `db`.
- Volume: `postgres-data` stores PostgreSQL data outside the container lifecycle.
- Environment variable: `DATABASE_URL` configures the Flask database connection.

## Important notes
- The sample password is for local learning only. Set a strong password in `.env` before running.
- Do not expose the database port publicly.
- `/applications` is intentionally open for local practice. Add authentication and authorization before deploying this project publicly.
- For a production deployment, use database migrations, stronger validation, HTTPS, secret management, backups, and access controls.
