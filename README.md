# Procrastination Buddy

## Overview

Procrastination Buddy is an amusing, yet functional app designed to help you find perfectly pointless tasks to put off important work. It serves as a companion when you're looking for something to do but want to avoid the real task at hand. 

**Unlike all the other apps that try to make you stop procrastinating, this one fully embraces it!** Finally, an app that doesn’t nag you to "get back on track" but instead encourages you to take a break with silly, fun tasks that keep you away from your to-do list. Whether you’re a master procrastinator or just need a break, this app offers a generation of distractions to keep you happily off-task.

## How It Looks

<p align="center">
  <a href="docs/frontend-light.png">
    <img src="docs/frontend-light.png" alt="Frontend Light" height="300px"/>
  </a>
  <a href="docs/frontend-dark.png">
    <img src="docs/frontend-dark.png" alt="Frontend Dark" height="300px"/>
  </a>
  <a href="docs/settings-light.png">
    <img src="docs/settings-light.png" alt="Settings Light" height="300px"/>
  </a>
  <a href="docs/help-light.png">
    <img src="docs/help-light.png" alt="Help Light" height="300px"/>
  </a>
</p>

## Getting Started

To begin, ensure that you have **Docker** and **Docker Compose** installed (or use **Docker Desktop**, which includes both), as well as a **bash** shell. On Windows, good options for a bash shell include `git-bash` or `msys`.

The main entry point for the project is the `./buddy.sh` script. Where you can simply start with `./buddy.sh start`.

```bash
Usage: ./buddy.sh <command>

Commands:
  start   Start the services, install models, and wait until everything is ready
  stop    Stop all running services
  test    Run all tests (API and E2E)
```

When everything is set up, head over to [http://localhost:8501](http://localhost:8501) in your browser (like Chrome or Firefox) and start generating tasks!

__NOTE__: The time required to generate a task depends on your computer's hardware. In general, the smaller (and faster) models perform best with the English language.

## Technology Map

![technology map](docs/technology-map.drawio.png)

The app is built using Docker and Docker Compose to containerize and orchestrate a few key services:

- A **frontend** powered by **Streamlit** that displays procrastination tasks.
- A **backend** built with **Flask** that interacts with the task generation model.
- An **Ollama service** that runs an AI model responsible for generating the tasks.
- A **PostgreSQL** Database for storing settings and tasks.

## Environment Variables

`buddy.sh start` / `docker compose up` work out of the box with sensible defaults. Copy [`.env.example`](.env.example) to `.env` to override any of these for your local setup:

| Variable | Used by | Default | Description |
| --- | --- | --- | --- |
| `POSTGRES_USER` | db, backend | `taskuser` | Postgres username |
| `POSTGRES_PASSWORD` | db, backend | `taskpass` | Postgres password |
| `POSTGRES_DB` | db, backend | `tasks` | Postgres database name |

These are set internally by `compose.yaml` and don't need overriding for local dev:

| Variable | Used by | Description |
| --- | --- | --- |
| `POSTGRES_HOST` / `POSTGRES_PORT` | backend | Address of the `db` service |
| `OLLAMA_URL` | backend | Address of the `ollama` service |
| `BACKEND_URL` | frontend | Address of the `backend` service |
| `SQL_ECHO` | backend | Set to `true` to log every SQL statement (default off) |

## API Reference

The backend exposes a small JSON API on port `5001`:

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/settings` | Fetch saved settings |
| `POST` | `/settings` | Save settings (`LANGUAGE`, `TIMEZONE`, `MODEL`, `PAGE_SIZE`) |
| `POST` | `/tasks` | Generate a new task (`language`, `model`) |
| `GET` | `/tasks` | List tasks (`skip`, `limit`, `favorite`) |
| `GET` | `/tasks/count` | Count tasks (`favorite`) |
| `POST` | `/tasks/<id>/like` | Update a task's favorite status (`like`: 0 or 1) |
| `DELETE` | `/tasks` | Delete tasks (`keep_favorites`) |
| `DELETE` | `/tasks/<id>` | Delete a single task, favorite or not (`404` if it doesn't exist) |
| `GET` | `/models/status` | Report a model's readiness (`model`): `ready`, `downloading` (with `detail`, `completed`, `total`), `error` or `not_downloaded` |
| `POST` | `/models/pull` | Start downloading a model in the background if it isn't ready or already downloading (`model`); returns `202` with its current status |

See [`tests/api`](tests/api) for a runnable Bruno collection covering every endpoint.

## Contributing

This is a personal hobby project and doesn't accept outside pull requests, issues or feature requests; they are closed without review. Want to change something? Fork it — the MIT License allows it. See [CONTRIBUTING.md](CONTRIBUTING.md) for why, plus local setup and testing instructions.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Enjoy procrastinating!**
