from django.urls import path

from errors import views

urlpatterns = [
    path("simulate/unauthorized", views.unauthorized, name="simulate-unauthorized"),
    path("simulate/forbidden", views.forbidden, name="simulate-forbidden"),
    path("simulate/bad_request", views.bad_request, name="simulate-bad-request"),
    path("simulate/nil_crash", views.nil_crash, name="simulate-nil-crash"),
    path("simulate/divide_by_zero", views.divide_by_zero, name="simulate-divide-by-zero"),
    path("simulate/name_error", views.name_error, name="simulate-name-error"),
    path(
        "simulate/service_unavailable",
        views.service_unavailable,
        name="simulate-service-unavailable",
    ),
    path("simulate/record_invalid", views.record_invalid, name="simulate-record-invalid"),
    path("simulate/runtime_crash", views.runtime_crash, name="simulate-runtime-crash"),
]
