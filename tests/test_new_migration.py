"""scripts/new_migration.py - how a revision gets written now that the Flask CLI
selects no estate. Each test runs it against a copy of migrations/, so nothing
is ever written into the real one."""

import glob
import os
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HEAD_FILE = "c4d8e1f2a7b5_timeline_events.py"


def _copy_migrations(tmp_path):
    target = tmp_path / "migrations"
    shutil.copytree(os.path.join(ROOT, "migrations"), target,
                    ignore=shutil.ignore_patterns("__pycache__"))
    return target


def _run(directory, message="probe"):
    env = {k: v for k, v in os.environ.items()
           if k not in ("ESTATES_ROOT", "ADMIN_PASSWORD", "SECRET_KEY")}
    return subprocess.run([sys.executable, "scripts/new_migration.py", "-m", message,
                           "--directory", str(directory)],
                          cwd=ROOT, env=env, capture_output=True, text=True)


def _versions(directory):
    return set(glob.glob(os.path.join(str(directory), "versions", "*.py")))


def test_models_matching_head_writes_nothing(tmp_path):
    migrations = _copy_migrations(tmp_path)
    before = _versions(migrations)
    result = _run(migrations)
    assert result.returncode == 0, result.stderr
    assert "nothing to write" in result.stdout
    assert _versions(migrations) == before


def test_a_model_change_becomes_a_revision(tmp_path):
    # Without the head revision, the models are ahead of the migrations by
    # exactly the timeline tables: the script has to write them.
    migrations = _copy_migrations(tmp_path)
    os.remove(migrations / "versions" / HEAD_FILE)
    before = _versions(migrations)
    result = _run(migrations, "timeline again")
    assert result.returncode == 0, result.stderr
    written = _versions(migrations) - before
    assert len(written) == 1, result.stdout
    body = open(written.pop()).read()
    assert "down_revision = 'b7e2c41f9a03'" in body
    assert "op.create_table('event'" in body
