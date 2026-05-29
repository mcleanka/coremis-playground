"""
Minimal HistoryModel stub for training purposes.
In real openIMIS, this lives in the 'core' module.
This replicates the key behaviors: UUID PK, soft-delete, audit fields, versioning.
"""
import uuid
from django.db import models
from django.utils import timezone


class HistoryModel(models.Model):
    """
    Base model that provides:
    - UUID primary key
    - Soft delete (is_deleted)
    - Audit timestamps (date_created, date_updated)
    - User tracking (user_created, user_updated)
    - Optimistic concurrency (version)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    is_deleted = models.BooleanField(default=False, db_index=True)
    date_created = models.DateTimeField(blank=True, null=True)
    date_updated = models.DateTimeField(blank=True, null=True)
    user_created = models.CharField(max_length=255, blank=True, null=True)
    user_updated = models.CharField(max_length=255, blank=True, null=True)
    version = models.IntegerField(default=1)

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        username = kwargs.pop('username', None)
        now = timezone.now()

        if not self.date_created:
            self.date_created = now
            if username:
                self.user_created = username

        self.date_updated = now
        if username:
            self.user_updated = username

        # Increment version on updates
        if self.pk and self.date_created != now:
            self.version += 1

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """
        Soft delete — never physically remove the row.
        Use hard_delete() if you truly need to remove it.
        """
        username = kwargs.pop('username', None)
        self.is_deleted = True
        self.save(username=username)

    def hard_delete(self, *args, **kwargs):
        """Actually remove from database (use with caution)."""
        super().delete(*args, **kwargs)
