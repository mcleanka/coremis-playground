"""Import projects from CSV (openIMIS style — with username for audit)."""
import csv
from django.core.management.base import BaseCommand
from pwp.models import Project


class Command(BaseCommand):
    help = "Import projects from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help="Path to projects CSV")
        parser.add_argument('--username', type=str, default='admin', help="Username for audit trail")

    def handle(self, *args, **options):
        username = options['username']
        created_count = 0
        updated_count = 0

        with open(options['csv_file'], 'r') as f:
            for row in csv.DictReader(f):
                try:
                    project = Project.objects.get(name=row['name'], is_deleted=False)
                    # Update existing
                    project.district = row['district']
                    project.sector = row['sector']
                    project.start_date = row['start_date']
                    project.end_date = row['end_date']
                    project.daily_wage = row['daily_wage']
                    project.target_workers = int(row['target_workers'])
                    project.status = row['status']
                    project.save(username=username)
                    updated_count += 1
                except Project.DoesNotExist:
                    # Create new
                    project = Project(
                        name=row['name'],
                        district=row['district'],
                        sector=row['sector'],
                        start_date=row['start_date'],
                        end_date=row['end_date'],
                        daily_wage=row['daily_wage'],
                        target_workers=int(row['target_workers']),
                        status=row['status'],
                    )
                    project.save(username=username)
                    created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done. Created: {created_count}, Updated: {updated_count}"
        ))
