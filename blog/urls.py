
from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import PostViewSet, CommentViewSet


router = DefaultRouter()
router.register("posts", PostViewSet, basename="post")


urlpatterns = [
    # Post API
    *router.urls,

    # Comment List and Create
    path(
        "posts/<int:post_pk>/comments/",
        CommentViewSet.as_view({
            "get": "list",
            "post": "create",
        }),
        name="post-comments",
    ),

    # Comment Retrieve, Update and Delete
    path(
        "posts/<int:post_pk>/comments/<int:pk>/",
        CommentViewSet.as_view({
            "get": "retrieve",
            "put": "update",
            "patch": "partial_update",
            "delete": "destroy",
        }),
        name="post-comment-detail",
    ),
]
