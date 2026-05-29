from rest_framework import serializers

from .constants import DepartmentDeleteModeChoices
from .models import Department, Employee


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = (
            "id",
            "department_id",
            "full_name",
            "position",
            "hired_at",
            "created_at",
        )


class DepartmentCreateSerializer(serializers.ModelSerializer):
    parent_id = serializers.PrimaryKeyRelatedField(
        source="parent",
        queryset=Department.objects.all(),
        allow_null=True,
        allow_empty=True,
        default=None,
    )

    class Meta:
        model = Department
        fields = (
            "id",
            "name",
            "parent_id",
            "created_at",
        )



class DepartmentSerializer(serializers.ModelSerializer):
    parent_id = serializers.PrimaryKeyRelatedField(
        source="parent",
        queryset=Department.objects.all(),
        allow_null=True,
        allow_empty=True,
        default=None,
    )

    employees = serializers.SerializerMethodField(read_only=True)
    children = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Department
        fields = (
            "id",
            "name",
            "parent_id",
            "created_at",
            "employees",
            "children",
        )

    def get_employees(self, obj):
        include = self.context.get("include_employees", True)

        if not include:
            return []

        return EmployeeSerializer(obj.employees.all(), many=True).data

    def get_children(self, obj):
        children = [desc for desc in self.context["descendants"] if desc.parent == obj]

        serializer = DepartmentSerializer(
            children,
            many=True,
            context={
                **self.context,
            },
        )

        return serializer.data


class DepartmentDetailParamsSerializer(serializers.Serializer):
    depth = serializers.IntegerField(min_value=1, max_value=5, required=False, default=1)
    include_employees = serializers.BooleanField(required=False, default=True)


class DepartmentDestroyParamsSerializer(serializers.Serializer):

    mode = serializers.ChoiceField(choices=DepartmentDeleteModeChoices.choices)
    reassign_to_department_id = serializers.PrimaryKeyRelatedField(queryset=Department.objects.all(), required=False, source="reassign_to_department")

    def validate(self, attrs):
        if attrs["mode"] == DepartmentDeleteModeChoices.cascade and attrs.get("reassign_to_department"):
            raise serializers.ValidationError(
                'Parameter "reassign_to_department_id" can be used only when mode=reassign!'
            )
        if attrs["mode"] == DepartmentDeleteModeChoices.reassign and not attrs.get("reassign_to_department"):
            raise serializers.ValidationError(
                'mode=reassign requires "reassign_to_department_id" parameter to be filled!'
            )

        return attrs