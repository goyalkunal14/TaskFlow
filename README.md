# TaskFlow — Full-Stack Project Management Application

A Jira-inspired workspace for organizing projects, collaborating with team members, assigning tasks and tracking progress. TaskFlow uses centralized policy-based access control (PBAC) rather than assigning fixed roles to users.

## Live demo

| Resource | Link |
|---|---|
| Frontend (Vercel) | [Open TaskFlow](https://frontend-gamma-rouge-fzi10qk15u.vercel.app/) |
| Backend (Render) | [Swagger API documentation](https://taskflow-api-rb26.onrender.com/docs) |
| OpenAPI specification | [OpenAPI JSON](https://taskflow-api-rb26.onrender.com/openapi.json) |
| Source code | [GitHub repository](https://github.com/goyalkunal14/TaskFlow) |

The free backend instance may take time to wake after inactivity. The backend root URL is not an application page; use `/docs` for API documentation.

## Features

- Account registration, login and logout using JWT authentication and Argon2 password hashing.
- Dashboard with total and active projects, total tasks, completed tasks, pending tasks and completion percentage.
- Create, view, update and delete projects; manage active status and project membership.
- Create, edit, assign and delete tasks subject to authorization policies.
- Kanban board and list views; Todo, In Progress and Completed statuses; drag and drop.
- Low, Medium and High priorities, due dates, search, filters and pagination.
- Light and dark themes and responsive layout.
- REST API, Swagger documentation, database migrations and automated CI checks.

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend | Python 3.12, FastAPI, Uvicorn, Pydantic |
| Database | PostgreSQL, Neon, SQLAlchemy, Alembic, psycopg |
| Authentication | JWT (HS256), Argon2 |
| Testing | pytest, GitHub Actions |
| Infrastructure | Docker, Docker Compose, Nginx, Render, Vercel |

## Architecture

```mermaid
flowchart LR
    U[Browser] --> V[React / Vercel]
    V -->|/api requests via rewrite| A[FastAPI / Render]
    A --> P[PBAC policy checks]
    A --> S[SQLAlchemy]
    S --> D[(Neon PostgreSQL)]
```

In local Docker development, Nginx serves the frontend and proxies API requests to FastAPI. In production, Vercel rewrites `/api/*` requests to Render, preserving the `/api` prefix. FastAPI validates input, authenticates requests and enforces authorization before accessing the database.

## Application screenshots

### Sign in

![Sign in](https://github.com/goyalkunal14/TaskFlow/blob/776ea155b601e5c68b5afb2c30d322c15cb586cc/Project%20Image%20Screen-shots/01-login.webp)

### Account registration

![Account registration](https://github.com/goyalkunal14/TaskFlow/blob/5f512b2c91164ca59388788427a08761ce742f2e/Project%20Image%20Screen-shots/02-registration.webp)

### Workspace dashboard

![Workspace dashboard](https://github.com/goyalkunal14/TaskFlow/blob/e6cc4589907f929b33491ad4068a4df5bbc43ec6/Project%20Image%20Screen-shots/03-dashboard.webp)

### Create project

![Create project](https://github.com/goyalkunal14/TaskFlow/blob/e6cc4589907f929b33491ad4068a4df5bbc43ec6/Project%20Image%20Screen-shots/04-create-project.webp)

### Project membership

![Project membership](https://github.com/goyalkunal14/TaskFlow/blob/e6cc4589907f929b33491ad4068a4df5bbc43ec6/Project%20Image%20Screen-shots/05-members.webp)

### All projects

![All projects](https://github.com/goyalkunal14/TaskFlow/blob/e6cc4589907f929b33491ad4068a4df5bbc43ec6/Project%20Image%20Screen-shots/06-projects.webp)

### Create task

![Create task](https://github.com/goyalkunal14/TaskFlow/blob/e6cc4589907f929b33491ad4068a4df5bbc43ec6/Project%20Image%20Screen-shots/07-create-task.webp)

### Kanban task board

![Kanban task board](https://github.com/goyalkunal14/TaskFlow/blob/e6cc4589907f929b33491ad4068a4df5bbc43ec6/Project%20Image%20Screen-shots/08-kanban.webp)

### Edit project

![Edit project](https://github.com/goyalkunal14/TaskFlow/blob/e6cc4589907f929b33491ad4068a4df5bbc43ec6/Project%20Image%20Screen-shots/09-edit-project.webp)

## Authorization (PBAC)

Authorization is centralized in `backend/policy.py`. Decisions depend on project membership, ownership, task creator/assignee and task state. Unknown actions are denied.

| Action | Policy |
|---|---|
| View project or tasks; create task | Project member |
| Update/delete project; manage members | Project owner who is a member |
| Update task | Member who is task creator or assignee |
| Delete task | Project owner who is a member, only when task is Todo |
| Complete task | Member; completion requires title, description, assignee and due date; update authorization also applies to edits |

Owners are automatically members and cannot be removed. Assigned tasks must be reassigned before removing a member. Protected requests use `Authorization: Bearer <token>`. Tokens expire after eight hours and logout revokes the token ID in the database.

## Database design

| Table | Purpose |
|---|---|
| `users` | User identity and hashed password |
| `projects` | Project metadata, owner and active flag |
| `members` | Many-to-many user/project membership |
| `tasks` | Project, creator, assignee, status, priority, due date and timestamps |
| `revoked_tokens` | Revoked JWT identifiers |

## REST API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/register` | Register user |
| POST | `/api/login` | Authenticate user |
| POST | `/api/logout` | Revoke token |
| GET | `/api/me` | Current user |
| GET | `/api/dashboard` | Dashboard statistics |
| GET / POST | `/api/projects` | List/create projects |
| GET / PUT / DELETE | `/api/projects/{pid}` | Read/update/delete project |
| GET / POST | `/api/projects/{pid}/members` | List/add members |
| DELETE | `/api/projects/{pid}/members/{uid}` | Remove member |
| GET / POST | `/api/projects/{pid}/tasks` | List/create tasks |
| GET / PUT / DELETE | `/api/projects/{pid}/tasks/{tid}` | Read/update/delete task |

Task listing supports `q`, `status`, `priority`, `page` and `size`. See Swagger for request schemas and response details.

## Repository structure

```text
TaskFlow/
├── .github/workflows/ci.yml
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── policy.py
│   ├── test_policy.py
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── migrations/
│   └── Dockerfile
├── frontend/
│   ├── src/
│   ├── package.json
│   ├── vite.config.ts
│   ├── vercel.json
│   ├── nginx.conf
│   └── Dockerfile
├── docs/screenshots/
├── .env.example
├── docker-compose.yml
└── README.md
```

## Local installation

Prerequisites: Git and Docker Desktop with Docker Compose.

```bash
git clone https://github.com/goyalkunal14/TaskFlow.git
cd TaskFlow
cp .env.example .env
```

Edit `.env` with a strong JWT secret and database password. Never commit `.env` or real credentials.

```bash
docker compose up --build
```

Open `http://localhost:5173` for the frontend and `http://localhost:8000/docs` for Swagger. Check startup with `docker compose ps -a` and `docker compose logs api`. Stop with `docker compose down` (do not add `-v` unless you intend to delete local database data).

### Development without Docker

Use Python 3.12 and Node.js 22. In Git Bash:

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate  # Windows Git Bash; on Linux/macOS use .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=.
export JWT_SECRET="replace-with-a-long-random-development-secret"
# DATABASE_URL defaults to local SQLite if unset
alembic upgrade head
uvicorn main:app --reload --port 8000
```

In a second terminal from the repository root:

```bash
cd frontend
npm install
npm run dev
```

## Production deployment

1. **Neon:** Create a PostgreSQL database and copy its connection string. Use a direct connection for migrations where appropriate. With psycopg 3, use the SQLAlchemy `postgresql+psycopg://` scheme.
2. **Render:** Create a Docker web service from the repository, with root directory `backend`, Dockerfile `./Dockerfile` and build context `.` relative to that root. Set `DATABASE_URL`, `JWT_SECRET` and `PORT=8000`. The backend must bind to `0.0.0.0`; run Alembic migrations before starting Uvicorn.
3. **Vercel:** Import the repository with root directory `frontend`, Vite preset, build command `npm run build`, output directory `dist` and install command `npm install`.
4. Ensure `frontend/vercel.json` forwards API requests to the backend and supports SPA navigation:

```json
{
  "rewrites": [
    { "source": "/api/:path*", "destination": "https://taskflow-api-rb26.onrender.com/api/:path*" },
    { "source": "/(.*)", "destination": "/index.html" }
  ]
}
```

The frontend uses relative `/api` requests; no database credentials or JWT secret belong in Vercel client-side variables. If using direct cross-origin requests instead, configure `CORS_ORIGINS` on the backend to allow the frontend origin.

## Testing and CI

```bash
cd backend
pip install -r requirements.txt
python -m pytest
```

From the repository root:

```bash
cd frontend
npm install
npm run build
```

GitHub Actions runs policy tests, builds the frontend and builds Docker images on push and pull request. A successful CI run and frontend build were observed during deployment; this is not a substitute for end-to-end testing.

### Manual integration checklist

- [ ] Register two test accounts and verify duplicate-email handling.
- [ ] Sign in and create a project; refresh to verify persistence.
- [ ] Add the second registered user as a project member.
- [ ] Create, assign and edit tasks; test all three statuses.
- [ ] Verify completion validation and dashboard counts.
- [ ] Verify search, filters, pagination and board/list views.
- [ ] Verify non-members cannot access projects and members cannot perform owner-only operations.
- [ ] Verify completed tasks cannot be deleted and logout invalidates the token.

## Design decisions and limitations

- PBAC policies are Python predicates, not a configurable external policy engine.
- Board pagination is global across columns; displayed column counts reflect the current page.
- Deletion is permanent; the UI asks for confirmation.
- JWT storage in localStorage simplifies the demo but increases XSS exposure. A hardened session approach, rate limiting and token cleanup are recommended for production.
- Dashboard aggregation currently occurs in application memory; SQL aggregation would improve scalability.
- The initial migration uses model metadata; future migrations should use explicit immutable operations.
- Refresh tokens and real-time synchronization are not implemented.
- Free hosting can introduce cold starts. Full integration and security testing remain necessary before production use.

## Author

**Kunal Goyal** — Full-Stack Engineer Assignment  
[GitHub profile](https://github.com/goyalkunal14)
