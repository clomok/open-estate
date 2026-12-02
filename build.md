# Build: Open Estate Dashboard

How it was built, why, and what changed. Install and run steps are in `README.md`;
the standing conventions are in `AGENTS.md`; the data model is in `docs/SCHEMA.md`.

## Stack and why

- **Python, Flask, SQLite, Jinja2 and plain CSS, no JS build step.** The app has to be
  runnable and readable ten or more years from now, so it uses tools that will still
  be around and needs no toolchain beyond Python.
- **One SQLite file per estate.** A backup is a file copy, and no query can see two
  estates (see `datasets/README.md`).
- **Server-rendered pages.** Simpler to maintain than a JS framework; every feature
  must justify its maintenance cost.
- **Mobile first.** A hybrid sidebar: fixed on desktop, a drawer on mobile.
- **Two kinds of content.** "Technical data" (for executing the plan) is kept visually
  apart from "family summaries" (for making decisions).

## Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-01-02 | SQLite WAL mode off (the default journal) | WAL gave `disk I/O error` on a Windows Docker bind mount. |
| 2026-01-01 | LF line endings forced by `.gitattributes` | The app is built on a Windows host and runs in a Linux container. |
| 2026-01-01 | Chart.js and its date adapter load from jsDelivr | The one exception to "no external CDNs". Offline, the two chart pages lose their charts; everything else works. Vendoring the two files into `src/static/` would end the exception. |
| 2026-09-23 | `backup_schema.py` is the single list export and restore read | Task, PropertyStructure, LocationPoint, RecurringBill, AssetVendor, TrustProfile and every beneficiary share were lost on a round trip while the app reported success. `tests/test_backup.py` now fails the build if a table is left out. |
| 2026-09-24 | Publish on `127.0.0.1` unless `BIND_ADDR` says otherwise; run as the host user (`PUID`/`PGID`) | On a flat network the bind address is the access control. A container user that does not own the bind mount cannot create its SQLite file. |
| 2026-10-15 | Every schema change is an Alembic migration, run at container start after a copy of each database | Real estates can only move forward. The v3 migration cannot be downgraded, so the copy in `backups/` is the way back. |
| 2026-10-15 | Several estates in one app, the estate in the URL (`/e/<slug>/`), no tenant columns | Two tabs on two estates must never write into each other, which a session cookie cannot promise. |
| 2026-10-15 | Old backup files convert one frozen step at a time (`v2_upgrade.py`, `v3_upgrade.py`) | Each step is the same code its migration runs on an old database, so any old backup still restores. |
| 2026-10-31 | Healthcheck probes with Python, not `curl` | `python:3.11-slim` has no `curl`; the old probe failed on every check. |

## Known gaps

- **The code mount.** `compose.yaml` mounts the repo over `/app` (`.:/app`), so the
  running container executes whatever is on disk, not the image it was built from.
  That breaks build-release-run separation: a release cannot be named or rolled back.
  The fix is to drop that mount and keep only `./instance:/app/instance`. Not done yet.
- **Authoring a migration.** Every revision in `migrations/versions/` predates the
  several-estates change. The database engine now exists only when an estate is
  selected (`g.estate`, `src/extensions.py`), and the Flask CLI selects none, so a bare
  `flask db migrate` has not been shown to work since. Until a helper exists, write the
  revision by hand or autogenerate it from an app context that sets `g.estate` on a
  throwaway estate. Read the draft either way: autogenerate cannot see renames or data
  moves (`b7e2c41f9a03_ledger_v3.py` is the model for a data move).

## Feature status

Done:

- Non-root container, `ops.ps1` and the Makefile for maintenance.
- The ledger: any asset, liability or equity holding, built-in types per side plus a
  custom type whose fields the user names. Valuations, structures, GPS pins, recurring
  bills and vendors on every holding.
- Contacts with relationship tags and professional roles.
- The trust at the root, with its details page. "Estimated death date" is hidden by
  default. A review schedule.
- Beneficiary shares by trust schedule, account TOD or will.
- The timeline: upcoming vs history split view, filters and saved views (LocalStorage).
- The Now page is home: overdue, this week, next 30 days, needs attention, recently
  done; one-tap done and snooze. The net-worth dashboard is `/overview`.
- Derived feeds: bills due, trust review, not verified lately, stale values,
  unreachable contacts, beneficiary gaps.
- Playbooks, with an editable default death-of-trustor playbook. The FAQ sits at the
  foot of the same page (`/faq` redirects there).
- Backup (JSON and HTML, plus the printed binder) and restore, covering every table.
- Several estates, switched from the sidebar, with protected estates refused by seed,
  wipe and restore.

Next:

1. **Document storage.** An upload folder setting, an `AssetDocument` model (file path,
   description, upload date), upload UI per holding, a gallery for receipts and titles.
2. **Notifications.** An email or push digest of the Now page. Not decided. It would
   need a scheduled script that builds `events.now_sections()` for today, an SMTP
   setting per site, and a "sent" record so a digest is not repeated.
3. **Transition protocol.** A printable "in case of emergency" view for trustees.

## Log

- 2026-12-01: `AI_INSTRUCTIONS.md` became `AGENTS.md` (conventions only, with a one-line
  `CLAUDE.md` that imports it). Feature status and history moved here; the data model
  moved to `docs/SCHEMA.md`.
