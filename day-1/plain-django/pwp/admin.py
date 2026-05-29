from django.contrib import admin
from .models import Project, Worker, Attendance


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'district', 'sector', 'status', 'start_date', 'end_date']
    list_filter = ['status', 'district', 'sector']
    search_fields = ['name']


@admin.register(Worker)
class WorkerAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'national_id', 'village', 'is_disabled']
    list_filter = ['village', 'is_disabled']
    search_fields = ['first_name', 'last_name', 'national_id']


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['worker', 'project', 'date', 'present']
    list_filter = ['present', 'date']
