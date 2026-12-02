# Open Estate Dashboard

**A durable, self-hosted, offline-first digital vault for family estate planning and transition management.**

![Status](https://img.shields.io/badge/Status-In%20Development-yellow)
![Stack](https://img.shields.io/badge/Stack-Python%20%7C%20Flask%20%7C%20SQLite%20%7C%20Docker-blue)

## 📋 The Goal

This project was born out of a need for a simple, resilient system to organize family trusts, assets, and emergency protocols. Unlike commercial SaaS products that might disappear or change pricing, this dashboard is designed to:

1.  **Last Decades:** Built on standard technologies (HTML, CSS, Python, SQLite) that will still be readable in 20+ years.
2.  **Run Offline:** No internet needed once deployed. The one exception: the net-worth and valuation charts load Chart.js from a CDN, so they stay blank offline.
3.  **Ensure Privacy:** Self-hosted on your own hardware (Raspberry Pi, NAS, or Desktop). Your data never leaves your house.

## 🧠 Core Philosophy

1.  **Simplicity First:** We avoid complex JavaScript frameworks. Server-side rendering ensures the app is fast, lightweight, and easy to maintain.
2.  **Consent for Complexity:** Every feature must justify its existence. If it adds maintenance burden, it is rejected.
3.  **Visual Clarity:** Differentiates "Technical Details" (for execution) from "Layman Summaries" (for decision making).
4.  **Durability:** Data is portable. One-click backups provide both a machine-readable JSON file and a human-readable HTML summary, and they carry the _whole_ database — `src/services/backup_schema.py` is the single list that export and restore both read, with a test that fails the build if a new table is ever left out of it.

## 🛠️ Tech Stack

- **Backend:** Python 3.11 + Flask
- **Database:** SQLite (Single file, easy to backup)
- **Frontend:** Jinja2 Templates + Minimal CSS (No build steps required)
- **Deployment:** Docker Compose (Containerized & Isolated)

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose installed on your machine.

### Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/clomok/open-estate.git
    cd open-estate
    ```

2.  **Create the site settings:**

    One app holds every estate (a demo set and one per trust). Its settings
    live in one file. See [`datasets/README.md`](datasets/README.md) for the full picture.

    ```bash
    cp datasets/site.env.example datasets/site.env
    # Edit it: set a fresh SECRET_KEY and ADMIN_PASSWORD (and PORT if 5000 is taken)
    ```

3.  **Run the App (Windows):**
    Use the included operations script:

    ```powershell
    .\ops.ps1
    # Select Option 1 (Update) to build and start the container
    ```

    **Run the App (Linux/Mac):**

    ```bash
    make up
    ```

4.  **Access:**
    Open your browser to the `PORT` set in `datasets/site.env` (5000 by default).
    The dropdown at the top of the sidebar shows which estate you are looking at,
    switches to another, and creates new ones. A fresh install starts with an
    empty `demo` estate; `make seed ESTATE=demo` fills it with the example family.

> Upgrading an install that ran one container per dataset? Stop it and run
> `make adopt DATASET=<name>` once per dataset - the new container refuses the
> old layout until you do.

## ✅ Tests

No container needed — the suite builds its estates in a temp folder:

```bash
pip install -r requirements-dev.txt
make test
```

Once per fresh clone, install the commit gate. It runs `make test` before every commit (using `venv/` or `.venv/` if the clone has one), refuses the commit on a failing test unless that test is listed in `tests/known-failing.txt`, and skips docs-only commits:

```bash
hooks/install.sh
```

## 🗺️ Roadmap

- [x] **Secure Infrastructure:** Non-root Docker container with Authentication.
- [x] **Ledger:** Any asset, liability or equity stake - built-in types per side plus a Custom type whose fields you name. Money in exact cents; net worth = assets − liabilities.
- [x] **The trust at the root:** One trust per estate holds everything; LLCs, corporations, retirement accounts and personal holdings attach to it as add-ons.
- [x] **Beneficiary shares:** Who inherits what percentage of each holding, by trust schedule, account TOD or will, with totals that flag anything short of 100%.
- [x] **Migrations, not wipes:** The container migrates its database on start and keeps a copy of the file first.
- [x] **Durability Layer:** JSON/HTML Backup & Restore system, covering every table.
- [x] **Multiple Estates:** One app, one database file per estate, switched from the sidebar dropdown — demo data and real trusts side by side, each real one protected from seed, wipe and restore.
- [ ] **Logic Engine:** Automated health checks (e.g., "Warn if Asset has no Beneficiary").
- [ ] **Document Storage:** Secure local upload for PDF trust documents.
- [ ] **Transition Protocol:** "In Case of Emergency" view for Trustees.

## ⚠️ Disclaimer

**This software is for organizational purposes only.** It is not a substitute for legal advice, a licensed attorney, or a financial advisor. Always consult with professionals regarding estate planning and trust administration.
