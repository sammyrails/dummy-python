# Django CRUD demo with Tracelit

Simple JSON API backed by local PostgreSQL, with endpoints that intentionally raise errors for telemetry testing.

## Setup

```bash
cd python
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env with your TRACELIT_API_KEY
createdb tracelit_django_development   # if it does not exist yet
python manage.py migrate
python manage.py runserver
```

## CRUD endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/users/` | List users |
| POST | `/users/` | Create user (`{"name":"...", "email":"..."}`) |
| GET | `/users/<id>/` | Show user |
| PUT/PATCH | `/users/<id>/` | Update user |
| DELETE | `/users/<id>/` | Delete user |
| GET | `/articles/` | List articles |
| POST | `/articles/` | Create article (`{"user_id":1, "title":"...", "body":"..."}`) |
| GET | `/articles/<id>/` | Show article |
| PUT/PATCH | `/articles/<id>/` | Update article |
| DELETE | `/articles/<id>/` | Delete article |

## Error simulation endpoints

These mirror the Ruby dummy app and produce real stack traces for Tracelit:

- `GET /simulate/unauthorized` — 401
- `GET /simulate/forbidden` — 403
- `GET /simulate/bad_request` — ValueError deep in call stack
- `GET /simulate/nil_crash` — AttributeError on None
- `GET /simulate/divide_by_zero` — ZeroDivisionError
- `GET /simulate/name_error` — NameError deep in call stack
- `GET /simulate/service_unavailable` — RuntimeError (simulated DB timeout)
- `GET /simulate/record_invalid` — Django ValidationError
- `GET /simulate/runtime_crash` — unhandled RuntimeError

## Tracelit

Tracelit starts automatically via `tracelit.integrations.django.TracelitConfig` in `INSTALLED_APPS`. Configure via `.env`:

```
TRACELIT_API_KEY=...
TRACELIT_SERVICE_NAME=django-crud-demo
TRACELIT_ENVIRONMENT=development
TRACELIT_ENDPOINT=http://localhost:4318
```

The SDK is installed from the local path `../../../sdk/python` (see `requirements.txt`).
