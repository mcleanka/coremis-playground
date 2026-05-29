# coremis-playground

Hands-on environments for the **openIMIS Developer Training** (Day 1 + Day 2).

---

## Quick Start

```bash
cd coremis-playground
./setup.sh          # creates venv, migrates all DBs, creates superuser, loads data
```

Credentials for every environment:  **admin / Training2026!**

---

## Directory Structure

```
coremis-playground/
├── setup.sh                  ← Run once to bootstrap everything
├── .venv/                    ← Shared Python virtual environment
│
├── day-1/
│   ├── data/                 ← Sample CSV files (projects, workers, attendance)
│   ├── plain-django/         ← Baseline Django project (no openIMIS patterns)
│   └── openimis-style/       ← openIMIS-style project with HistoryModel + audit
│
└── day-2/
    ├── exercise-a/           ← Add supervisor_phone field + migration
    ├── exercise-b/           ← Convert Worker from Model → HistoryModel
    └── exercise-c/           ← Convert plain graphene.Mutation → OpenIMISMutation
```

---

## Using the Shared venv

All five environments share one virtual environment:

```bash
PYTHON=/home/classic/projects/coremis-playground/.venv/bin/python
```

Or activate it once:

```bash
source .venv/bin/activate     # then use "python" directly
```

---

## Day 1 Exercises

### plain-django
A minimal Django app. Shows how `models.Model` works without any openIMIS additions.

```bash
cd day-1/plain-django
$PYTHON manage.py shell
>>> from pwp.models import Project; Project.objects.all()
```

### openimis-style
Same app built with openIMIS conventions: `HistoryModel`, audit fields, soft-delete.

```bash
cd day-1/openimis-style
$PYTHON manage.py shell
>>> from pwp.models import Project
>>> p = Project.objects.filter(is_deleted=False).first()
>>> p.user_created, p.date_created
```

---

## Day 2 Exercises

### Exercise A — Add a Field + Migration

Starting state: `Project` and `Worker` both use `HistoryModel`. The DB has 3 projects, 5 workers, 6 attendance rows.

**Task:** Add `supervisor_phone = models.CharField(max_length=20, blank=True)` to `Worker`, then:

```bash
cd day-2/exercise-a
$PYTHON manage.py makemigrations pwp --name add_supervisor_phone
$PYTHON manage.py migrate
$PYTHON manage.py showmigrations pwp   # should show [X] 0001 and [X] 0002
```

### Exercise B — Convert to HistoryModel

Starting state: `Worker` extends plain `models.Model` — no audit fields, no soft-delete.

**Task:** Change `Worker` to extend `HistoryModel`, add the required `UserForeignKey` for `user_created` / `user_updated`, then re-migrate.

```bash
cd day-2/exercise-b
# Edit pwp/models.py — change Worker(models.Model) → Worker(HistoryModel)
$PYTHON manage.py makemigrations pwp --name use_history_model
$PYTHON manage.py migrate
```

### Exercise C — OpenIMISMutation

Starting state: `pwp/schema.py` has a plain `graphene.Mutation` (no auth, no audit).  
Reference solution: `pwp/schema_solution.py`.

**Task:** Convert `CreateProject` to use `OpenIMISMutation` with a service layer.

```bash
cd day-2/exercise-c
# Edit pwp/schema.py following the pattern in core/schema.py
$PYTHON manage.py shell -c "import pwp.schema; print('Schema loaded OK')"
```

---

## Common Commands

| Task                         | Command                                        |
|------------------------------|------------------------------------------------|
| Open Django shell            | `$PYTHON manage.py shell`                      |
| Run migrations               | `$PYTHON manage.py migrate`                    |
| Generate new migration       | `$PYTHON manage.py makemigrations pwp`         |
| Show migration state         | `$PYTHON manage.py showmigrations pwp`         |
| Import projects from CSV     | `$PYTHON manage.py import_projects FILE.csv --username admin` |
| Import workers from CSV      | `$PYTHON manage.py import_workers FILE.csv --username admin`  |
| Import attendance from CSV   | `$PYTHON manage.py import_attendance FILE.csv --username admin` |
| Reset an exercise DB         | `rm db.sqlite3 && $PYTHON manage.py migrate`   |
| Full reset (re-run setup)    | `cd coremis-playground && ./setup.sh`          |
