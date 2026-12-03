# TaskFlow
A Jira-inspired project workspace with React, TypeScript, Tailwind CSS, FastAPI, PostgreSQL and centralized policy-based access control (PBAC). No roles are assigned to users.

## Run
Copy `.env.example` to `.env`, replace the JWT secret and database password, then run `docker compose up --build`. Open http://localhost:5173. Register an account, create a project, register a second account to test membership, and add its email from the project Members dialog. API docs: http://localhost:8000/docs (OpenAPI JSON: `/openapi.json`). Stop with `docker compose down`; add `-v` only to erase data.

## Architecture
Browser → Nginx → FastAPI → SQLAlchemy → PostgreSQL. `models.py` contains relational persistence; `policy.py` contains centralized authorization; `main.py` contains REST handlers, validation and authentication. Alembic applies the initial schema on startup. Users and projects have a many-to-many membership table; tasks reference their project, creator and optional assignee. JWTs expire after eight hours; logout revokes the token ID in the database. Passwords use Argon2. Project/task queries are scoped to membership. The frontend includes dashboard, project listing, project details, task detail/edit modal, search, filters, pagination, drag and drop, light/dark mode and responsive layout.

## API
`POST /api/register`, `/api/login`, `/api/logout`; `GET /api/me`, `/api/dashboard`; `GET/POST /api/projects`; `GET/PUT/DELETE /api/projects/{pid}`; `GET/POST /api/projects/{pid}/members`; `DELETE /api/projects/{pid}/members/{uid}`; `GET/POST /api/projects/{pid}/tasks`; `GET/PUT/DELETE /api/projects/{pid}/tasks/{tid}`. Task list accepts q, status, priority, page and size. Use Bearer JWT for protected endpoints. Interactive Swagger describes request bodies and responses.

## Decisions and trade-offs
Project owner is automatically a member; only owner manages membership. Owner cannot be removed. Assigned tasks must be reassigned before member removal. Completion requires title, description, due date and assignee. Active projects use an explicit active flag. Board pagination is global across columns, so counts are for the current page. Deletion is permanent and confirmed in the UI. Policies are Python predicates, not configurable JSON. The UI is intentionally custom rather than a component library. JWT storage in localStorage simplifies the demo but increases XSS exposure; production should use a hardened cookie/session approach, HTTPS, rate limiting, secret management and token cleanup. Dashboard aggregates in application memory; SQL aggregation would improve large-scale performance. Initial migration uses current model metadata; future migrations should be immutable explicit operations. API handlers could be further split into routers/services. No refresh tokens or real-time synchronization are implemented.

## Tests and local development
`cd backend && pip install -r requirements.txt && pytest`. For local SQLite development run `alembic upgrade head` then `uvicorn main:app --reload`. In another terminal `cd frontend && npm install && npm run dev`. Environment: DATABASE_URL, JWT_SECRET, CORS_ORIGINS (backend); DB_PASSWORD and JWT_SECRET (Compose). CI installs dependencies, runs policy tests, builds frontend and Docker images. Docker execution and browser interaction need verification in your environment.

## Git / submission
Initialize a repository and make meaningful commits as you review and develop the implementation; do not claim a fabricated development history. Include this README, Docker configuration, environment sample, migrations and Swagger URL in submission. Review all code and policies before interview.
