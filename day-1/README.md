# Day 1 – Live Session Setup

Two side-by-side Django projects demonstrating the same app:

- `plain-django/` — standard Django (models.Model)
- `openimis-style/` — openIMIS approach (HistoryModel with UUID, soft-delete, audit)

## Quick Start

### 1. Set up plain-django

```bash
cd day-1/plain-django
pip install django
python manage.py makemigrations pwp
python manage.py migrate
python manage.py createsuperuser --username admin --email admin@test.com
```

### 2. Set up openimis-style

```bash
cd day-1/openimis-style
pip install django
python manage.py makemigrations core pwp
python manage.py migrate
python manage.py createsuperuser --username admin --email admin@test.com
```

## Live Demo: Import Data

### Plain Django

```bash
cd day-1/plain-django
python manage.py import_projects ../data/projects.csv
python manage.py import_workers ../data/workers.csv
python manage.py import_attendance ../data/attendance.csv
```

### openIMIS Style

```bash
cd day-1/openimis-style
python manage.py import_projects ../data/projects.csv --username admin
python manage.py import_workers ../data/workers.csv --username admin
python manage.py import_attendance ../data/attendance.csv --username admin
```

## Live Demo: Verify in Shell

### Plain Django

```bash
cd day-1/plain-django
python manage.py shell
```

```python
from pwp.models import Project, Worker, Attendance

Project.objects.count()      # 3
Worker.objects.count()       # 5
Attendance.objects.count()   # 6

# Who attended Kalembo Road Repair?
p = Project.objects.get(name="Kalembo Road Repair")
for att in p.attendance_records.filter(present=True):
    print(f"  {att.worker.first_name} {att.worker.last_name} on {att.date}")
```

### openIMIS Style

```bash
cd day-1/openimis-style
python manage.py shell
```

```python
from pwp.models import Project, Worker, Attendance

Project.objects.filter(is_deleted=False).count()  # 3
Worker.objects.filter(is_deleted=False).count()   # 5

# Who attended?
p = Project.objects.get(name="Kalembo Road Repair", is_deleted=False)
for att in p.attendance_records.filter(present=True, is_deleted=False):
    print(f"  {att.worker.first_name} {att.worker.last_name} on {att.date}")

# Audit trail
for proj in Project.objects.filter(is_deleted=False):
    print(f"  {proj.name} — created by '{proj.user_created}' at {proj.date_created}")
```

## Live Demo: Break/Fix

```bash
cd day-1/openimis-style
python manage.py import_workers ../data/workers_bad.csv --username admin
```

Expected output:

```
Line 3: missing national_id — skipped
Line 4: missing first_name — skipped
Done. Created: 1, Updated: 1, Errors: 2
```

## Live Demo: Soft Delete vs Hard Delete

```python
# openIMIS style shell
from pwp.models import Worker

w = Worker.objects.get(national_id="NID-001", is_deleted=False)
print(w.first_name)  # John

# Soft delete (openIMIS way)
w.delete(username="admin")

# Still in DB!
Worker.objects.filter(national_id="NID-001").count()          # 1
Worker.objects.filter(national_id="NID-001", is_deleted=False).count()  # 0

# Check audit
w.refresh_from_db()
print(f"Deleted by: {w.user_updated}, version: {w.version}")
```

## Live Demo: SQL Verification

```bash
python manage.py dbshell
```

```sql
-- Plain Django
SELECT id, name, district FROM pwp_project;

-- openIMIS: notice UUID ids and audit columns
SELECT id, name, is_deleted, date_created, user_created, version FROM pwp_project;

-- See the soft-deleted worker
SELECT id, first_name, national_id, is_deleted, user_updated FROM pwp_worker;
```

## File Structure

```
day-1/
├── data/                          ← Shared CSV files
│   ├── projects.csv
│   ├── workers.csv
│   ├── attendance.csv
│   └── workers_bad.csv            ← For break/fix exercise
├── plain-django/                  ← Standard Django project
│   ├── manage.py
│   ├── project/
│   │   ├── settings.py
│   │   └── urls.py
│   └── pwp/
│       ├── models.py
│       ├── admin.py
│       ├── apps.py
│       └── management/commands/
│           ├── import_projects.py
│           ├── import_workers.py
│           └── import_attendance.py
└── openimis-style/                ← openIMIS approach
    ├── manage.py
    ├── project/
    │   ├── settings.py
    │   └── urls.py
    ├── core/
    │   ├── models.py              ← HistoryModel stub
    │   └── apps.py
    └── pwp/
        ├── models.py              ← Uses HistoryModel
        ├── apps.py
        └── management/commands/
            ├── import_projects.py
            ├── import_workers.py
            └── import_attendance.py
```
