from django.db import transaction
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from drf_spectacular.utils import extend_schema, extend_schema_view
from mptt.exceptions import InvalidMove

from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .models import Department
from .serializers import (
    DepartmentSerializer,
    EmployeeSerializer,
    DepartmentDetailParamsSerializer,
    DepartmentDestroyParamsSerializer,
    DepartmentCreateSerializer,
)
from .services import delete_department


class DepartmentCreateView(generics.CreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentCreateSerializer

@extend_schema_view(
    retrieve=extend_schema(parameters=[DepartmentDetailParamsSerializer, ],),
    destroy=extend_schema(parameters=[DepartmentDestroyParamsSerializer, ]),
)
class DepartmentDetailViewSet(ModelViewSet):

    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer

    def _get_detail_params(self):
        params_serializer = DepartmentDetailParamsSerializer(data=self.request.GET)
        params_serializer.is_valid(raise_exception=True)

        return params_serializer.validated_data["depth"], params_serializer.validated_data["include_employees"]

    def get_serializer_context(self):
        context = super().get_serializer_context()

        depth, include_employees = self._get_detail_params()
        max_level = depth + 0

        descendants = Department.objects.filter(pk=self.kwargs["pk"]).get_descendants().filter(level__lte=max_level)

        context["descendants"] = descendants
        context["include_employees"] = include_employees

        return context

    def update(self, request, *args, **kwargs):
        try:
            return super().update(request, *args, **kwargs)
        except InvalidMove:
            return Response(status=status.HTTP_409_CONFLICT)

    def perform_destroy(self, instance):
        params_serializer = DepartmentDestroyParamsSerializer(data=self.request.GET)
        params_serializer.is_valid(raise_exception=True)

        try:
            delete_department(
                instance,
                params_serializer.validated_data["mode"],
                department_assign_to=params_serializer.validated_data.get("reassign_to_department")
            )
        except InvalidMove:
            return Response(status=status.HTTP_409_CONFLICT)

        return Response(status=status.HTTP_204_NO_CONTENT)



class EmployeeCreateView(generics.CreateAPIView):
    serializer_class = EmployeeSerializer

    def create(self, request, *args, **kwargs):
        department = get_object_or_404(
            Department,
            pk=self.kwargs["pk"],
        )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(department=department)

        return Response(serializer.data, status=201)
