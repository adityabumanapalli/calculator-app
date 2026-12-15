# Calculator App

A small full-stack calculator built to learn the full development and DevOps cycle.
It has a browser UI, a REST API and a database that stores your calculation history.

| Layer | Technology | Cost |
|---|---|---|
| UI | HTML, CSS, JavaScript (no framework) | Free |
| API | Python + [FastAPI](https://fastapi.tiangolo.com/) | Free, open source |
| Database | SQLite (local) or PostgreSQL (Docker / cloud) | Free, open source |
| Packaging | Docker | Free |
| CI pipeline | GitHub Actions | Free for public repos |

## How the pieces talk to each other

```
 Browser (UI)                 FastAPI server                    Database
 ─────────────                ──────────────                    ────────
 user taps "="  ──POST /api/calculate──▶  evaluate expression
                                          save row  ───INSERT───▶  calculations table
                ◀──── JSON {result} ────
 load history   ──GET /api/history────▶   read rows ───SELECT───▶
                ◀──── JSON [ ... ] ─────
```

## Project structure

```
calculator-app/
├── app/
│   ├── main.py          # API routes; also serves the UI
│   ├── calculator.py    # Safe maths evaluator (never uses eval())
│   ├── database.py      # Database connection (reads DATABASE_URL)
│   ├── models.py        # Database table definition
│   ├── schemas.py       # Request/response JSON shapes
│   └── static/          # The UI: index.html, style.css, app.js
├── tests/               # Automated tests (pytest)
├── .github/workflows/ci.yml   # CI pipeline
├── Dockerfile           # How to package the app as a container
├── docker-compose.yml   # App + PostgreSQL together
├── requirements.txt     # Runtime dependencies
└── requirements-dev.txt # + test and lint tools
```

## Run it locally (SQLite, simplest)

Needs Python 3.12 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000 for the calculator and http://localhost:8000/docs for interactive API docs.
A `calculator.db` file is created automatically.

## Run it with Docker + PostgreSQL

Needs [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
cp .env.example .env               # then edit the password
docker compose up --build
```

Open http://localhost:8000. Stop with `Ctrl+C`; `docker compose down -v` also deletes the data.

## Run the tests and linter

```bash
pytest -v
ruff check .
ruff format --check .
```

## API

| Method | Path | What it does |
|---|---|---|
| `POST` | `/api/calculate` | Body `{"expression": "(2+3)*4"}` → saves and returns the result |
| `GET` | `/api/history?limit=20` | Most recent calculations, newest first |
| `DELETE` | `/api/history` | Clears all history |
| `GET` | `/health` | Returns `{"status": "ok"}` if the app and database are up |

Supported operators: `+ - * / % **` and parentheses.

## Put it on GitHub

```bash
git init
git add .
git commit -m "Initial commit: calculator app"
git branch -M main
git remote add origin https://github.com/<your-username>/calculator-app.git
git push -u origin main
```

After the push, open the **Actions** tab on GitHub to watch the CI pipeline run.

## How this maps to the DevOps cycle

1. **Plan:** the requirements are the features above.
2. **Code:** `app/`, kept in Git. Make changes on a branch and open a pull request.
3. **Build:** the `Dockerfile` packages the app into an image.
4. **Test:** `tests/` runs automatically in CI on every push and pull request.
5. **Release / deploy:** next step (see below).
6. **Operate / monitor:** `/health` endpoint and Docker `HEALTHCHECK`; logs go to stdout.

## Next steps to try

- **Deploy it:** connect the repo to a free host such as [Render](https://render.com) (as a Docker web service) and add a free PostgreSQL database there. Set `DATABASE_URL` in the host's environment settings.
- **Continuous deployment:** add a job to `ci.yml` that pushes the Docker image to GitHub Container Registry and triggers the deploy.
- **Branch protection:** in GitHub settings, require CI to pass before a pull request can merge to `main`.
- **Database migrations:** replace `create_all()` with [Alembic](https://alembic.sqlalchemy.org/) when you start changing tables.
