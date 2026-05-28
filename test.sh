#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"
RUN_ID="${RUN_ID:-$(date +%s)}"

pretty() {
  python3 -m json.tool
}

request() {
  local method="$1"
  local path="$2"
  shift 2
  curl -sS -X "$method" "$BASE_URL$path" "$@"
}

crud() {
  local bob_email="bob-${RUN_ID}@example.com"
  local jane_email="jane-${RUN_ID}@example.com"

  echo "== Create users =="
  request POST /users/ \
    -H "Content-Type: application/json" \
    -d "{\"name\":\"Bob Smith\",\"email\":\"${bob_email}\"}" | pretty

  request POST /users/ \
    -H "Content-Type: application/json" \
    -d "{\"name\":\"Jane Doe\",\"email\":\"${jane_email}\"}" | pretty

  local bob_id jane_id
  bob_id="$(request GET /users/ | python3 -c "import json,sys; users=json.load(sys.stdin); print(next(u['id'] for u in users if u['email']=='${bob_email}'))")"
  jane_id="$(request GET /users/ | python3 -c "import json,sys; users=json.load(sys.stdin); print(next(u['id'] for u in users if u['email']=='${jane_email}'))")"

  echo
  echo "== Create articles =="
  request POST /articles/ \
    -H "Content-Type: application/json" \
    -d "{\"user_id\":${bob_id},\"title\":\"Getting Started with Django\",\"body\":\"Django is a web framework.\"}" | pretty

  request POST /articles/ \
    -H "Content-Type: application/json" \
    -d "{\"user_id\":${jane_id},\"title\":\"OpenTelemetry in Production\",\"body\":\"Observability is critical.\"}" | pretty

  local article_one_id
  article_one_id="$(request GET /articles/ | python3 -c "import json,sys; articles=json.load(sys.stdin); print(next(a['id'] for a in articles if a['user_id']==${bob_id}))")"

  request POST /articles/ \
    -H "Content-Type: application/json" \
    -d "{\"user_id\":${bob_id},\"title\":\"ClickHouse at Scale\",\"body\":\"ClickHouse handles billions of rows.\"}" | pretty

  echo
  echo "== List resources =="
  echo "--- GET /users/ ---"
  request GET /users/ | pretty
  echo "--- GET /articles/ ---"
  request GET /articles/ | pretty

  echo
  echo "== Read single resources =="
  echo "--- GET /users/${bob_id} ---"
  request GET "/users/${bob_id}/" | pretty
  echo "--- GET /articles/${article_one_id} ---"
  request GET "/articles/${article_one_id}/" | pretty

  echo
  echo "== Update article =="
  request PATCH "/articles/${article_one_id}/" \
    -H "Content-Type: application/json" \
    -d '{"title":"Getting Started with Django — Updated"}' | pretty

  echo
  echo "== Update user =="
  request PATCH "/users/${bob_id}/" \
    -H "Content-Type: application/json" \
    -d '{"name":"Bob Smith Jr."}' | pretty

  echo
  echo "== 404 (missing resource) =="
  curl -sS -o /dev/null -w "GET /users/999999/: HTTP %{http_code}\n" "$BASE_URL/users/999999/"

  echo
  echo "CRUD run complete."
}

smoke() {
  local alice_email="alice-${RUN_ID}@example.com"

  echo "== Healthy requests =="
  echo "--- GET /users/ ---"
  curl -sS -o /dev/null -w "HTTP %{http_code}\n" "$BASE_URL/users/"
  echo "--- GET /articles/ ---"
  curl -sS -o /dev/null -w "HTTP %{http_code}\n" "$BASE_URL/articles/"

  echo
  echo "== CRUD smoke =="
  request POST /users/ \
    -H "Content-Type: application/json" \
    -d "{\"name\":\"Alice\",\"email\":\"${alice_email}\"}" | pretty

  local alice_id
  alice_id="$(request GET /users/ | python3 -c "import json,sys; users=json.load(sys.stdin); print(next(u['id'] for u in users if u['email']=='${alice_email}'))")"

  request POST /articles/ \
    -H "Content-Type: application/json" \
    -d "{\"user_id\":${alice_id},\"title\":\"Smoke test article\",\"body\":\"quick check\"}" | pretty

  echo
  echo "== Error simulation (expect 500s) =="
  for path in runtime_crash nil_crash divide_by_zero name_error bad_request service_unavailable record_invalid; do
    echo "--- GET /simulate/$path ---"
    curl -sS -o /dev/null -w "HTTP %{http_code}\n" "$BASE_URL/simulate/$path" || true
  done

  echo
  echo "== Expected 401/403 =="
  curl -sS -o /dev/null -w "unauthorized: HTTP %{http_code}\n" "$BASE_URL/simulate/unauthorized"
  curl -sS -o /dev/null -w "forbidden: HTTP %{http_code}\n" "$BASE_URL/simulate/forbidden"

  echo
  echo "Smoke run complete."
}

usage() {
  cat <<EOF
Usage: $(basename "$0") [command]

Commands:
  crud   Run happy-path CRUD requests (default)
  smoke  Run quick smoke checks (healthy requests + error endpoints)
EOF
}

cmd="${1:-crud}"

case "$cmd" in
  crud)
    crud
    ;;
  smoke)
    smoke
    ;;
  -h|--help|help)
    usage
    ;;
  *)
    echo "Unknown command: $cmd" >&2
    usage >&2
    exit 1
    ;;
esac
