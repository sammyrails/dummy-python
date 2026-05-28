from django.http import JsonResponse
from django.views.decorators.http import require_GET

from articles.models import User


@require_GET
def unauthorized(request):
    return JsonResponse(
        {"error": "Unauthorized", "message": "Missing or invalid authentication token"},
        status=401,
    )


@require_GET
def forbidden(request):
    return JsonResponse(
        {"error": "Forbidden", "message": "You do not have permission to access this resource"},
        status=403,
    )


@require_GET
def bad_request(request):
    parse_request_payload()


@require_GET
def nil_crash(request):
    user = None
    user.email.upper()


@require_GET
def divide_by_zero(request):
    total = 100
    per_page = 0
    result = total / per_page
    return JsonResponse({"result": result})


@require_GET
def name_error(request):
    load_config()


@require_GET
def service_unavailable(request):
    simulate_database_call()


@require_GET
def record_invalid(request):
    user = User(email=None)
    user.full_clean()
    user.save()


@require_GET
def runtime_crash(request):
    return JsonResponse(
        {"error": "RuntimeError", "message": "intentional test crash"},
        status=500,
    )


def load_config():
    build_settings()


def build_settings():
    return AppSettings.Config.fetch("timeout")


def parse_request_payload():
    validate_schema()


def validate_schema():
    coerce_types()


def coerce_types():
    raise ValueError('Invalid value for field "amount": expected int, got "abc"')


def simulate_database_call():
    fetch_from_cache()


def fetch_from_cache():
    connect_to_primary()


def connect_to_primary():
    raise RuntimeError("Connection to primary database timed out after 30000ms")


class AppSettings:
    class Config:
        @staticmethod
        def fetch(key):
            raise NameError(f"name 'MISSING_CONFIG' is not defined")
