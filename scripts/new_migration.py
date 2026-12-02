"""Write a new Alembic revision by comparing src/models.py with the schema the
existing revisions build. Run it on the host, from the repo root:

    python3 scripts/new_migration.py -m "add holding notes"

Why not `flask db migrate`: the database engine exists only once an estate is
selected (`g.estate`, src/extensions.py), and the Flask CLI selects none, so
every `flask db` command stops at "No estate is selected". This script builds a
throwaway estate in a temporary folder, brings it to head, autogenerates
against it, and deletes it. No real estate is read or touched, and no site
password or key is needed.

Read the draft before committing it. Autogenerate cannot see a rename or a data
move; `migrations/versions/b7e2c41f9a03_ledger_v3.py` is the model for a data
move. Applying revisions to real estates is scripts/upgrade_db.py's job.
"""

import argparse
import glob
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
# Importing app builds the module-level app, which refuses to start without
# these. This process serves nothing, so placeholders do; real ones still win.
os.environ.setdefault("ADMIN_PASSWORD", "unused-by-new-migration")
os.environ.setdefault("SECRET_KEY", "unused-by-new-migration")

from flask import g  # noqa: E402
from flask_migrate import migrate, upgrade  # noqa: E402

from app import create_app  # noqa: E402
from config import Config  # noqa: E402
from src import estates  # noqa: E402
from src.extensions import db  # noqa: E402

MIGRATIONS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "migrations"))
SCRATCH = "scratch"


def _drop_if_empty(context, revision, directives):
    """migrations/env.py drops an empty autogenerate only when the Flask CLI ran
    it (it reads config.cmd_opts); called from here it would write a revision
    that does nothing. Same rule, without depending on the CLI."""
    if directives and directives[0].upgrade_ops.is_empty():
        directives[:] = []


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("-m", "--message", required=True, help="what the revision does")
    ap.add_argument("--directory", default=MIGRATIONS, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    versions = os.path.join(args.directory, "versions")

    with tempfile.TemporaryDirectory() as root:
        class ScratchConfig(Config):
            ESTATES_ROOT = root

        app = create_app(ScratchConfig)
        os.makedirs(estates.estate_dir(root, SCRATCH), exist_ok=True)
        with app.app_context():
            g.estate = SCRATCH
            before = set(glob.glob(os.path.join(versions, "*.py")))
            upgrade(directory=args.directory)
            app.extensions["migrate"].configure_args["process_revision_directives"] = \
                _drop_if_empty
            migrate(directory=args.directory, message=args.message)
            written = sorted(set(glob.glob(os.path.join(versions, "*.py"))) - before)
            db.engine.dispose()

    if not written:
        print("[new_migration] the models match the migrations: nothing to write.")
        return 0
    for path in written:
        print(f"[new_migration] wrote {os.path.relpath(path)}. Read it before you commit it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
