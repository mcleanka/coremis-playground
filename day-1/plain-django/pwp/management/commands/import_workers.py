"""Import workers from CSV."""
import csv
from django.core.management.base import BaseCommand
from pwp.models import Worker


class Command(BaseCommand):
    help = "Import workers from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help="Path to workers CSV")

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0

        with open(options['csv_file'], 'r') as f:
            for row in csv.DictReader(f):
                _, created = Worker.objects.update_or_create(
                    national_id=row['national_id'],
                    defaults={
                        'first_name': row['first_name'],
                        'last_name': row['last_name'],
                        'village': row['village'],
                        'phone': row.get('phone', ''),
                        'is_disabled': row['is_disabled'].lower() == 'true',
                    }
                )
                if created:
                    created_count += 1
                else:
                    updated_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Done. Created: {created_count}, Updated: {updated_count}"
        ))
