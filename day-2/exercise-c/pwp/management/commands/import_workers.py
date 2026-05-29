"""Import workers from CSV (openIMIS style — with username for audit)."""
import csv
from django.core.management.base import BaseCommand
from pwp.models import Worker


class Command(BaseCommand):
    help = "Import workers from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help="Path to workers CSV")
        parser.add_argument('--username', type=str, default='admin', help="Username for audit trail")

    def handle(self, *args, **options):
        username = options['username']
        created_count = 0
        updated_count = 0
        errors = []

        with open(options['csv_file'], 'r') as f:
            for line_num, row in enumerate(csv.DictReader(f), start=2):
                # Validate required fields
                if not row.get('national_id', '').strip():
                    errors.append(f"Line {line_num}: missing national_id — skipped")
                    continue
                if not row.get('first_name', '').strip():
                    errors.append(f"Line {line_num}: missing first_name — skipped")
                    continue

                try:
                    worker = Worker.objects.get(national_id=row['national_id'].strip(), is_deleted=False)
                    # Update existing
                    worker.first_name = row['first_name'].strip()
                    worker.last_name = row['last_name'].strip()
                    worker.village = row['village'].strip()
                    worker.phone = row.get('phone', '').strip()
                    worker.is_disabled = row['is_disabled'].strip().lower() == 'true'
                    worker.save(username=username)
                    updated_count += 1
                except Worker.DoesNotExist:
                    # Create new
                    worker = Worker(
                        national_id=row['national_id'].strip(),
                        first_name=row['first_name'].strip(),
                        last_name=row['last_name'].strip(),
                        village=row['village'].strip(),
                        phone=row.get('phone', '').strip(),
                        is_disabled=row['is_disabled'].strip().lower() == 'true',
                    )
                    worker.save(username=username)
                    created_count += 1

        if errors:
            for e in errors:
                self.stderr.write(self.style.WARNING(e))

        self.stdout.write(self.style.SUCCESS(
            f"Done. Created: {created_count}, Updated: {updated_count}, Errors: {len(errors)}"
        ))
