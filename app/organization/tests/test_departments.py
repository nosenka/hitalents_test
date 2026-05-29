import pytest
from rest_framework import status
from rest_framework.test import APIClient

from organization.models import Department
from organization.tests.factories import DepartmentFactory


pytestmark = pytest.mark.django_db


class TestCreateDepartmentApi:
    """ТЗ допускает что достаточно одного теста, пусть будет 2"""

    def setup_method(self):
        self.client = APIClient()
        self.url = "/api/departments/"

    def test_create_root_department(self):
        response = self.client.post(
            self.url,
            data={
                "name": "Backend",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        data = response.json()

        assert data["name"] == "Backend"
        assert data["parent_id"] is None

        department = Department.objects.get(id=data["id"])

        assert department.name == "Backend"
        assert department.parent is None

    def test_create_child_department(self):
        parent = DepartmentFactory(name="Engineering")

        response = self.client.post(
            self.url,
            data={
                "name": "Backend",
                "parent_id": parent.id,
            },
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        department = Department.objects.get(name="Backend")

        assert department.parent_id == parent.id