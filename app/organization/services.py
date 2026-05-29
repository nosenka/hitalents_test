from django.db import transaction

from organization.constants import DepartmentDeleteModeChoices
from organization.models import Department, Employee


def delete_department(
        department: Department,
        mode: DepartmentDeleteModeChoices,
        department_assign_to: Department=None
):
    # Есть аналогичная проверка на уровне валидации параметров
    # Если сюда попала не правильная комбинация параметров - эта наша ошибка, как разработчиков, падаем громко
    assert (mode == DepartmentDeleteModeChoices.cascade and not department_assign_to) or \
           (mode == DepartmentDeleteModeChoices.reassign and department_assign_to)

    if mode == DepartmentDeleteModeChoices.cascade:
        department.delete()
    elif mode == DepartmentDeleteModeChoices.reassign:
        with transaction.atomic():
            Employee.objects.filter(department_id=department).update(department_id=department_assign_to.pk)

            # В задаче сказано, что делать с сотрудниками, но не сказано что делать с дочерними подразделениями
            # Предположим, что их так же нужно перенести
            for dep in Department.objects.filter(parent_id=department):
                # Тут будет много sql запросов, но одним UPDATE тут не обойтись
                # django-mptt так же должен обновить служебные поля, для этого должен быть вызван .save()
                dep.move_to(department_assign_to)
                dep.save()

            department.delete()
