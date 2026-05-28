import json

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from articles.models import Article, User


def _parse_json(request):
    if not request.body:
        return {}
    return json.loads(request.body.decode("utf-8"))


def _user_payload(user: User) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "created_at": user.created_at.isoformat(),
        "updated_at": user.updated_at.isoformat(),
    }


def _article_payload(article: Article) -> dict:
    return {
        "id": article.id,
        "user_id": article.user_id,
        "title": article.title,
        "body": article.body,
        "created_at": article.created_at.isoformat(),
        "updated_at": article.updated_at.isoformat(),
    }


@require_http_methods(["GET", "POST"])
@csrf_exempt
def users(request):
    if request.method == "GET":
        return JsonResponse([_user_payload(u) for u in User.objects.all()], safe=False)

    payload = _parse_json(request)
    user = User.objects.create(
        name=payload.get("name", ""),
        email=payload.get("email", ""),
    )
    return JsonResponse(_user_payload(user), status=201)


@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
@csrf_exempt
def user_detail(request, user_id):
    user = get_object_or_404(User, pk=user_id)

    if request.method == "GET":
        return JsonResponse(_user_payload(user))

    if request.method == "DELETE":
        user.delete()
        return JsonResponse({}, status=204)

    payload = _parse_json(request)
    if "name" in payload:
        user.name = payload["name"]
    if "email" in payload:
        user.email = payload["email"]
    user.save()
    return JsonResponse(_user_payload(user))


@require_http_methods(["GET", "POST"])
@csrf_exempt
def articles(request):
    if request.method == "GET":
        return JsonResponse(
            [_article_payload(a) for a in Article.objects.select_related("user")],
            safe=False,
        )

    payload = _parse_json(request)
    user = get_object_or_404(User, pk=payload["user_id"])
    article = Article.objects.create(
        user=user,
        title=payload.get("title", ""),
        body=payload.get("body", ""),
    )
    return JsonResponse(_article_payload(article), status=201)


@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
@csrf_exempt
def article_detail(request, article_id):
    article = get_object_or_404(Article.objects.select_related("user"), pk=article_id)

    if request.method == "GET":
        return JsonResponse(_article_payload(article))

    if request.method == "DELETE":
        article.delete()
        return JsonResponse({}, status=204)

    payload = _parse_json(request)
    if "title" in payload:
        article.title = payload["title"]
    if "body" in payload:
        article.body = payload["body"]
    if "user_id" in payload:
        article.user = get_object_or_404(User, pk=payload["user_id"])
    article.save()
    return JsonResponse(_article_payload(article))
