#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────
# openIMIS Developer Training — Playground Setup Script
#
# Usage:
#   cd /path/to/coremis-playground
#   chmod +x setup.sh
#   ./setup.sh
# ─────────────────────────────────────────────────────────────────────
set -e
PLAYGROUND="$(cd "$(dirname "$0")" && pwd)"
VENV="$PLAYGROUND/.venv"
PYTHON="$VENV/bin/python"
DATA="$PLAYGROUND/day-1/data"

echo ""
echo "=================================================="
echo "  openIMIS Training Playground — Setup"
echo "=================================================="
echo ""

# ── 0. Pull latest changes ────────────────────────────
if git -C "$PLAYGROUND" rev-parse --git-dir &>/dev/null; then
  echo "[0/5] Pulling latest changes from remote..."
  git -C "$PLAYGROUND" pull --ff-only || echo "       (pull skipped — nothing to update or no remote)"
else
  echo "[0/5] Not a git repository — skipping pull."
fi

# ── 1. Virtual environment ────────────────────────────
if [ ! -f "$PYTHON" ]; then
  echo "[1/5] Creating virtual environment..."
  python3 -m venv "$VENV"
else
  echo "[1/5] Virtual environment already exists — skipping."
fi

# ── 2. Install packages ───────────────────────────────
echo "[2/5] Installing packages (django, graphene-django)..."
"$VENV/bin/pip" install django graphene-django --quiet

# ── 3. Migrate all environments ───────────────────────
echo "[3/5] Running migrations..."

for DIR in \
  "$PLAYGROUND/day-1/plain-django" \
  "$PLAYGROUND/day-1/openimis-style" \
  "$PLAYGROUND/day-2/exercise-a" \
  "$PLAYGROUND/day-2/exercise-b" \
  "$PLAYGROUND/day-2/exercise-c"
do
  NAME=$(basename $(dirname $DIR))/$(basename $DIR)
  echo "  → $NAME"
  # Remove stale DB so we always start clean
  rm -f "$DIR/db.sqlite3"
  # Remove existing migrations for day-2 exercises (re-generate clean)
  rm -f "$DIR/pwp/migrations/0001_initial.py" 2>/dev/null || true
  cd "$DIR"
  "$PYTHON" manage.py makemigrations pwp --name initial 2>/dev/null || true
  "$PYTHON" manage.py migrate --verbosity 0
done

# ── 4. Create superuser ───────────────────────────────
echo "[4/5] Creating superuser (admin / Training2026!) ..."

for DIR in \
  "$PLAYGROUND/day-1/plain-django" \
  "$PLAYGROUND/day-1/openimis-style" \
  "$PLAYGROUND/day-2/exercise-a" \
  "$PLAYGROUND/day-2/exercise-b" \
  "$PLAYGROUND/day-2/exercise-c"
do
  cd "$DIR"
  DJANGO_SUPERUSER_PASSWORD="Training2026!" \
  "$PYTHON" manage.py createsuperuser \
    --username admin \
    --email admin@training.local \
    --noinput 2>/dev/null || true
done

# ── 5. Load sample data ───────────────────────────────
echo "[5/5] Loading sample data into Day 1 and exercise-a..."

for DIR in \
  "$PLAYGROUND/day-1/plain-django" \
  "$PLAYGROUND/day-1/openimis-style" \
  "$PLAYGROUND/day-2/exercise-a"
do
  cd "$DIR"
  "$PYTHON" manage.py import_projects  "$DATA/projects.csv"   --username admin -q 2>/dev/null || \
  "$PYTHON" manage.py import_projects  "$DATA/projects.csv"   --username admin 2>/dev/null || true
  "$PYTHON" manage.py import_workers   "$DATA/workers.csv"    --username admin 2>/dev/null || true
  "$PYTHON" manage.py import_attendance "$DATA/attendance.csv" --username admin 2>/dev/null || true
done

# ── Done ──────────────────────────────────────────────
echo ""
echo "=================================================="
echo "  Setup complete!"
echo ""
echo "  Credentials:   username=admin   password=Training2026!"
echo ""
echo "  Day 1  →  cd day-1/openimis-style  &&  $PYTHON manage.py shell"
echo "  Day 2A →  cd day-2/exercise-a      &&  $PYTHON manage.py shell"
echo "  Day 2B →  cd day-2/exercise-b      &&  $PYTHON manage.py shell"
echo "  Day 2C →  cd day-2/exercise-c      &&  $PYTHON manage.py shell"
echo ""
echo "  Python path:  $PYTHON"
echo "=================================================="
