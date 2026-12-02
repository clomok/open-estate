# AGENTS.md: Open Estate Dashboard

A self-hosted web app a family uses to organize a trust's holdings, people, bills and transition steps, one SQLite file per estate.
Stack: Python 3.11 · Flask 3 + SQLAlchemy 2 + Flask-Migrate (Alembic) · SQLite · Jinja2 + plain CSS, no JS build · runs as one container (gunicorn).

Read next, only when the task needs it: `README.md` (install and run it) ·
`build.md` (why it is built this way, feature status, the change log, dead ends) ·
`docs/SCHEMA.md` (the data model) · `datasets/README.md` (how several estates share one app).

## Folder map

| Path | Holds |
|---|---|
| `app.py` | the app factory, `/e/<slug>/` URL handling, Jinja filters |
| `src/models.py` | the schema. `src/holding_types.py` is the one list of holding types |
| `src/routes/` | blueprints. `main`, `manage`, `settings`, `binder` mount under `/e/<estate>/`; `auth`, `estates` do not |
| `src/services/` | logic: `backup_schema.py` (what a backup covers), `feeds.py` (derived timeline items), `events.py`, `playbooks.py`, export/import, `v2_upgrade.py`/`v3_upgrade.py` |
| `src/templates/` · `src/static/css/` | pages and styles |
| `migrations/versions/` | Alembic revisions |
| `scripts/` | `upgrade_db.py` (migrate), `new_migration.py` (write a revision), `estate_admin.py` (list/adopt/wipe), `seed_example.py` (demo data) |
| `tests/` | pytest; each test builds its estates in a temp folder. `tests/known-failing.txt` lists failures the commit gate lets through |
| `hooks/` | the tracked pre-commit gate and its installer |
| `instance/` | runtime state: `estates.json` + `estates/<slug>/estate.db` + `backups/`. Git-ignored. Never commit it, never point a test at it |
| `datasets/site.env.example` | the site settings template. The real `site.env` is git-ignored |
| `compose.yaml` · `Dockerfile` · `Makefile` · `ops.ps1` | the container and its commands (`ops.ps1` is the Windows twin of the Makefile) |

## Commands

Run from the repo root. Tests run on the host; everything else runs through Compose.

| Job | Command |
|---|---|
| Run (dev) | `make up` (needs `datasets/site.env`); Windows: `.\ops.ps1 -Run update` |
| Test, all | `pip install -r requirements-dev.txt` once, then `make test` |
| Test, one file | `python3 -m pytest tests/test_routes.py -q` |
| Migrate | automatic: the container runs `scripts/upgrade_db.py` before gunicorn, copying each estate's database to its `backups/` first. By hand, one estate: `make shell`, then `python scripts/upgrade_db.py --estate <slug>` (no flag = every estate) |
| New migration | on the host: `python3 scripts/new_migration.py -m "<what it does>"`, then read the draft. Never `flask db …`: the CLI selects no estate, so every `flask db` command fails |
| Seed / wipe one estate | `make seed ESTATE=demo` · `make wipe ESTATE=demo` (no default; refused on a protected estate) |
| Gate | `hooks/install.sh` once per fresh clone installs `hooks/pre-commit`. It leaves the pre-push hook alone |
| Lint / types | None yet. |
| Health | `curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:5000/login` → `200` (the port is `PORT` in `site.env`) |

## Where new things go

- A new estate page or route → the blueprint in `src/routes/` it belongs to, with a test in `tests/`. Build links with `url_for`; it fills the estate slug from `g.estate`. Never pass it by hand.
- A new table or column → `src/models.py` plus a new revision in `migrations/versions/`. A new model also goes in `src/services/backup_schema.py` in the same commit. Write the revision with `scripts/new_migration.py`; it cannot see a rename or a data move (`b7e2c41f9a03_ledger_v3.py` is the model for one).
- A new holding type → `src/holding_types.py`, nowhere else. Its thresholds (`verify_days`, `revalue_days`) live on the type.
- A new derived timeline item → one `Feed(...)` in `FEEDS` in `src/services/feeds.py`, with a unique `prefix`.
- A new page → `src/templates/`, styles in `src/static/css/style.css`.
- A new script → `scripts/`. It takes `--estate <slug>` and sets `g.estate` inside its own `app.app_context()`, one context per estate. It runs inside the container (`make shell`); one that writes into the source tree, like `new_migration.py`, runs on the host, since the container holds no source mount.
- A new dependency → `requirements.txt`, pinned with `==`. Test-only → `requirements-dev.txt`.
- A new doc → `docs/<topic>.md`. A decision or a change → a line in `build.md`.

## Do not

- Do not commit `instance/`, `datasets/*.env` or `scripts/seed.py`. They hold a real family's data and secrets.
- Do not edit a shipped migration, and never wipe and recreate a schema. A protected estate only moves forward by migration.
- Do not change the backup layout without bumping `BACKUP_VERSION` and adding a frozen upgrade step, so old backup files still restore.
- Do not delete a derived event's row. The feed would bring the item straight back; mark it done instead.
- Do not move estate selection into the session or default `g.estate`. The URL is what keeps two tabs on two estates apart.
- Do not hide or drop the estate dropdown. It is what stops someone editing a real estate while believing it is the demo.
- Do not put real data in a seed script. Real data moves by Settings → Download Backup and Settings → Restore.
- Do not enable SQLite WAL mode. It broke on Windows Docker bind mounts.
- Do not add a CDN or any other external script. Chart.js (and its date adapter) on `dashboard.html` and `holding_details.html` is the one exception.
- Do not change the `127.0.0.1` default bind in `compose.yaml`.
- Do not turn money into dollars outside `src/money.py` and the `currency` filter. Money is integer cents.
- Do not mount the source into the container. The code is the image; ship it by rebuilding (`make up` builds first). Write state only under `instance/`, the one mount.

## Before you commit

1. `make test` passes. `tests/test_migrations.py` fails if models and migrations disagree; `tests/test_backup.py` fails if a table is missing from `backup_schema.py`. `hooks/pre-commit` runs `make test` for you (using `venv/` or `.venv/` if the clone has one) and skips docs-only commits. A test in `tests/known-failing.txt` may fail; never add one to make a run pass.
2. A schema change ships with its migration and a test that runs it.
3. A changed command, folder or rule is updated in this file, in the same commit.
4. A behavior change adds a line to the log in `build.md`.
5. Commit only the files you changed, with the paths named.
6. This repo is public. No real names, account numbers, addresses, hostnames or private paths in any committed file or commit message.
