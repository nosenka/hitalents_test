from django.db import models
from django.core.exceptions import ValidationError
from mptt.fields import TreeForeignKey
from mptt.models import MPTTModel


class Department(MPTTModel):
    name = models.CharField(max_length=200, blank=False)

    parent = TreeForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["parent", "name"],
                name="unique_department_name_per_parent",
            )
        ]

    def clean(self):
        self.name = self.name.strip()

    def __str__(self):
        return self.name


class Employee(models.Model):
    department = models.ForeignKey(
        Department,
        related_name="employees",
        on_delete=models.CASCADE,
    )

    full_name = models.CharField(max_length=200, blank=False)
    position = models.CharField(max_length=200, blank=False)
    hired_at = models.DateField(null=True, blank=True, default=None)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        self.full_name = self.full_name.strip()

    def __str__(self):
        return self.full_name
