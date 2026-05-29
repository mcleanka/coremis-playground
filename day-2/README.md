# Day 2 – Hands-On Exercises

Each folder is an **independent** Django project you can run separately.

## Setup (once)

```bash
cd /home/classic/projects/coremis-playground/day-2
pip install django graphene-django  # if not already installed
```

## Exercise A: Add a Field (20 min)

**Goal:** Add `supervisor_phone` to the Project model.

```bash
cd exercise-a
python3 manage.py makemigrations pwp --name initial
python3 manage.py migrate
# Import data from day-1 if desired, or just test with shell
python3 manage.py shell
>>> from pwp.models import Project
>>> p = Project(name="Test", district="Lilongwe", sector="Roads",
...     start_date="2026-08-01", end_date="2026-10-31",
...     daily_wage=3500, target_workers=10)
>>> p.save(username="admin")
```

Now add `supervisor_phone = models.CharField(max_length=20, blank=True, default="")` to Project in `pwp/models.py`, then:

```bash
python3 manage.py makemigrations pwp --name add_supervisor_phone
python3 manage.py migrate
python3 manage.py shell
>>> from pwp.models import Project
>>> p = Project.objects.filter(is_deleted=False).first()
>>> p.supervisor_phone = "+265999111222"
>>> p.save(username="admin")
>>> print(f"{p.name}: {p.supervisor_phone}")
```

## Exercise B: Convert to HistoryModel (25 min)

**Goal:** Convert `Worker` from `models.Model` to `HistoryModel`.

```bash
cd exercise-b
python3 manage.py makemigrations pwp --name initial
python3 manage.py migrate
```

Notice that Worker currently extends `models.Model` (no UUID, no audit).
Edit `pwp/models.py` — change `class Worker(models.Model):` → `class Worker(HistoryModel):`.

```bash
python3 manage.py makemigrations pwp --name convert_worker_to_historymodel
python3 manage.py migrate
python3 manage.py shell
>>> from pwp.models import Worker
>>> w = Worker(first_name="Test", last_name="User",
...     national_id="TEST-001", village="Demo")
>>> w.save(username="trainer")
>>> print(type(w.id))       # uuid.UUID
>>> print(w.user_created)   # trainer
>>> print(w.version)        # 1
```

## Exercise C: Convert Mutation to OpenIMISMutation (25 min)

**Goal:** Convert `CreateProject` from plain graphene.Mutation to OpenIMISMutation with a service layer.

```bash
cd exercise-c
python3 manage.py makemigrations pwp --name initial
python3 manage.py migrate
```

Look at:

- `pwp/schema.py` — the "before" state (plain mutation)
- `pwp/services.py` — the service class (already written)
- `pwp/schema_solution.py` — the target state (for reference)
- `core/schema.py` — the OpenIMISMutation base class

Your task: Edit `pwp/schema.py` to use `OpenIMISMutation` and delegate to `ProjectService`.

## Key Rules

| Pattern   | Plain Django                 | openIMIS                                        |
| --------- | ---------------------------- | ----------------------------------------------- |
| Save      | `obj.save()`                 | `obj.save(username="who")`                      |
| Delete    | `obj.delete()`               | `obj.is_deleted=True; obj.save(username="who")` |
| Query     | `.objects.all()`             | `.objects.filter(is_deleted=False)`             |
| New field | `null=True` or `default=...` | Same, but always test with .save(username=)     |
