from django.db import models


class DepartmentDeleteModeChoices(models.TextChoices):
    cascade = "cascade", "Cascade"
    reassign = "reassign", "Reassign"