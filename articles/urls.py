from django.urls import path

from articles import views

urlpatterns = [
    path("users/", views.users, name="users"),
    path("users/<int:user_id>/", views.user_detail, name="user-detail"),
    path("articles/", views.articles, name="articles"),
    path("articles/<int:article_id>/", views.article_detail, name="article-detail"),
]
