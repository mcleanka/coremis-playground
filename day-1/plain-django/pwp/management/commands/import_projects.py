"""Import projects from CSV."""
import csv
from django.core.management.base import BaseCommand
from pwp.models import Project


class Command(BaseCommand):
    help = "Import projects from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help="Path to projects CSV")

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0

        with open(options['csv_file'], 'r') as f:
            for row in csv.DictReader(f):
                _, created = Project.objects.update_or_create(
                    name=row['name'],
                    defaults={
                        'district': row['district'],
                        'sector': row['sector'],
                        'start_date': row['start_date'],
                        'end_date': row['end_date'],
                        'daily_wage': row['daily_wage'],
                        'target_workers': int(row['target_workers']),
                        'status': row['status'],
                    }
                )
                if created:
                    created_count += 1
                else:
                    updated_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done. Created: {created_count}, Updated: {updated_count}"
        ))
