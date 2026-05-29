from core.models import HistoryModel
from django.db import models


class Project(HistoryModel):
    """A public works project."""
    name = models.CharField(max_length=255)
    district = models.CharField(max_length=100)
    sector = models.CharField(max_length=50)
    start_date = models.DateField()
    end_date = models.DateField()
    daily_wage = models.DecimalField(max_digits=10, decimal_places=2)
    target_workers = models.PositiveIntegerField()
    status = models.CharField(max_length=20, default="DRAFT")

    def __str__(self):
        return f"{self.name} ({self.district})"


class Worker(models.Model):
    """A person enrolled in public works — NOT YET CONVERTED.
    
    Exercise B: Convert this to HistoryModel.
    """
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    national_id = models.CharField(max_length=50, unique=True)
    village = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True)
    is_disabled = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.national_id})"


class Attendance(HistoryModel):
    """Daily attendance record linking a worker to a project."""
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="attendance_records")
    worker = models.ForeignKey(Worker, on_delete=models.CASCADE, related_name="attendance_records")
    date = models.DateField()
    present = models.BooleanField(default=True)

    class Meta:
        unique_together = [['project', 'worker', 'date']]

    def __str__(self):
        status = "✓" if self.present else "✗"
        return f"{status} {self.worker} @ {self.project.name} on {self.date}"
