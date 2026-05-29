"""Import attendance from CSV (openIMIS style — with username for audit)."""
import csv
from django.core.management.base import BaseCommand
from pwp.models import Project, Worker, Attendance


class Command(BaseCommand):
    help = "Import attendance from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help="Path to attendance CSV")
        parser.add_argument('--username', type=str, default='admin', help="Username for audit trail")

    def handle(self, *args, **options):
        username = options['username']
        created_count = 0
        errors = []

        with open(options['csv_file'], 'r') as f:
            for line_num, row in enumerate(csv.DictReader(f), start=2):
                try:
                    project = Project.objects.get(name=row['project_name'], is_deleted=False)
                except Project.DoesNotExist:
                    errors.append(f"Line {line_num}: project '{row['project_name']}' not found")
                    continue

                try:
                    worker = Worker.objects.get(national_id=row['worker_national_id'], is_deleted=False)
                except Worker.DoesNotExist:
                    errors.append(f"Line {line_num}: worker '{row['worker_national_id']}' not found")
                    continue

                attendance, created = Attendance.objects.get_or_create(
                    project=project,
                    worker=worker,
                    date=row['date'],
                    is_deleted=False,
                    defaults={'present': row['present'].lower() == 'true'}
                )
                if created:
                    # Re-save to set audit fields (get_or_create bypasses custom save)
                    attendance.save(username=username)
                    created_count += 1

        if errors:
            for e in errors:
                self.stderr.write(self.style.WARNING(e))

        self.stdout.write(self.style.SUCCESS(
            f"Done. Created: {created_count}, Errors: {len(errors)}"
        ))
