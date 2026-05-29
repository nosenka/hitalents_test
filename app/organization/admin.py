from django.contrib import admin
from mptt.admin import MPTTModelAdmin
from organization.models import Department, Employee


@admin.register(Department)
class DepartmentAdmin(MPTTModelAdmin):
    listdisplay = ('name', )
    searchfields = ('name', )


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    listdisplay = ('full_name', 'position', 'hired_at')
    searchfields = ('full_name', )
