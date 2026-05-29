from django.urls import path

from .views import (
    DepartmentCreateView,
    EmployeeCreateView,
    DepartmentDetailViewSet,
)

urlpatterns = [
    path("departments/", DepartmentCreateView.as_view(),),
    path("departments/<int:pk>", DepartmentDetailViewSet.as_view({"get": "retrieve", "patch": "partial_update", "delete": "destroy"}),),
    path("departments/<int:pk>/employees/", EmployeeCreateView.as_view(),),
]
