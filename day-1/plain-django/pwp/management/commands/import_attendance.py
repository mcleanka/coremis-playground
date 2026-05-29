"""Import attendance records from CSV."""
import csv
from django.core.management.base import BaseCommand
from pwp.models import Project, Worker, Attendance


class Command(BaseCommand):
    help = "Import attendance from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help="Path to attendance CSV")

    def handle(self, *args, **options):
        created_count = 0
        errors = []

        with open(options['csv_file'], 'r') as f:
            for line_num, row in enumerate(csv.DictReader(f), start=2):
                try:
                    project = Project.objects.get(name=row['project_name'])
                except Project.DoesNotExist:
                    errors.append(f"Line {line_num}: project '{row['project_name']}' not found")
                    continue

                try:
                    worker = Worker.objects.get(national_id=row['worker_national_id'])
                except Worker.DoesNotExist:
                    errors.append(f"Line {line_num}: worker '{row['worker_national_id']}' not found")
                    continue

                _, created = Attendance.objects.get_or_create(
                    project=project,
                    worker=worker,
                    date=row['date'],
                    defaults={'present': row['present'].lower() == 'true'}
                )
                if created:
                    created_count += 1

        if errors:
            for e in errors:
                self.stderr.write(self.style.WARNING(e))

        self.stdout.write(self.style.SUCCESS(
            f"Done. Created: {created_count}, Errors: {len(errors)}"
        ))
