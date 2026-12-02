# The data model (schema v4)

The model lives in `src/models.py`; the holding types in `src/holding_types.py`. How to
change either is in `AGENTS.md`. Each estate is its own database with this schema.

- **Entity:** exactly one root per estate, `kind = trust`, `is_root = 1` (enforced in
  the database). It carries the trust's name, dates, review schedule and transition
  dates; the Trust page edits it. Other kinds (`corporation`, `llc`,
  `retirement_account`, `individual`) are optional add-ons with `parent_id` = the root.
- **Holding:** the ledger. `side` ∈ `asset` · `liability` · `equity`, `type_code`,
  `value_cents` (always positive; the side gives the sign), `attributes` (JSON,
  validated against the type registry), `entity_id` (NULL = in the trust), `owner_id`,
  `ownership_pct` (equity), `secured_by_id` (liability → an asset). Net worth = Σ assets
  − Σ liabilities; equity is reported beside it, not inside it.
- **`src/holding_types.py`:** the one list of types, per side, with each field's `type`
  and `sensitivity`. Every side has `custom`, whose fields the user names.
- **Person:** `kind` (individual / organisation) and any number of **PersonRole** rows.
- **BeneficiaryDesignation:** holding, person, `percentage`, `kind` (`trust_schedule` ·
  `account_tod` · `will`). Deleting a person with shares is refused.
- **Valuation:** dated history per holding (`value_cents`); the newest sets the
  holding's value.
- **Sub-items on every holding:** `PropertyStructure`, `LocationPoint`, `RecurringBill`
  (`amount_cents`), `HoldingVendor`.
- **Event:** the timeline. `kind` (task · deadline · renewal · review · milestone ·
  memory), `date` (nullable = undated), `done_at`, `assignee_id`, `phase` (now ·
  planning · transition · administration), optional links to a holding / entity /
  person, `source`, and `repeat_every` + `repeat_unit` (done spawns the next one,
  counted from the event's own date).
- **Derived items are not rows.** `src/services/feeds.py` computes them on every read.
  Each has a `source` key with its cycle after the `@` (`bill:42@2026-11-01`,
  `verify:holding:7@never`). Touching one (done, snooze, note) writes ONE event with
  that source; `uq_event_source` makes a second impossible, and the feed skips any
  source that has a row. Done runs the feed's `on_done`, which moves the record to its
  next cycle (a bill's next due date, a verified stamp), so the next cycle is a new key.
- **Playbook / PlaybookStep:** steps are `offset_days` after a trigger date, with a
  `who_role` (a `PERSON_ROLES` code) and a document to find. A run writes one event per
  step, `phase=transition`, source `playbook:<id>@<date>:step:<step id>`, so running
  twice adds nothing. Setting the trust's `date_death_actual` offers the
  `death_of_trustor` playbook.
- **Every table:** `created_at`, `updated_at`, `last_verified` (set only by "mark
  verified").
- **Money is integer cents; dates are `Date`.**
- **Foreign keys are enforced** (`PRAGMA foreign_keys=ON` on every connection,
  `src/extensions.py`).

## Backups

`src/services/backup_schema.py` is the one list of what a backup covers; export and
restore both read it. Serialization is driven off the column types, so a new column on
an existing model is covered automatically; a new model must be added to the list.
`BACKUP_VERSION` is `4.0`. Older files convert one frozen step at a time:
`src/services/v2_upgrade.py` (v1/v2 → v3), then `src/services/v3_upgrade.py` (v3 → v4:
task + milestone → event, plus the default playbook). A v5 gets its own step.
