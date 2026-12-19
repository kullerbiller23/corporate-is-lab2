from django.contrib import admin

from .models import Department, Employee

admin.site.register(Department)

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'position', 'department', 'hired_at')
    list_filter = ('department',)
    search_fields = ('full_name', 'position')
