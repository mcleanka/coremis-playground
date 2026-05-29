"""
PWP Services — Exercise C target state.

This is what the mutation should delegate to after conversion.
Separates business logic from GraphQL layer.
"""
from django.core.exceptions import ValidationError
from .models import Project


class ProjectService:
    def __init__(self, user):
        self.user = user

    def create_project(self, **data):
        """Create a project with validation."""
        # Business rule: end_date must be after start_date
        if data['end_date'] <= data['start_date']:
            raise ValidationError("End date must be after start date")

        # Business rule: daily_wage must be positive
        from decimal import Decimal
        if Decimal(str(data['daily_wage'])) <= 0:
            raise ValidationError("Daily wage must be positive")

        project = Project(
            name=data['name'],
            district=data['district'],
            sector=data['sector'],
            start_date=data['start_date'],
            end_date=data['end_date'],
            daily_wage=data['daily_wage'],
            target_workers=data['target_workers'],
        )
        project.save(username=self.user.username)
        return project

    def update_project(self, project_id, **data):
        """Update a project."""
        project = Project.objects.get(id=project_id, is_deleted=False)
        for key, value in data.items():
            setattr(project, key, value)
        project.save(username=self.user.username)
        return project

    def delete_project(self, project_id):
        """Soft-delete a project."""
        project = Project.objects.get(id=project_id, is_deleted=False)
        project.delete(username=self.user.username)
