
from django.db import models
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.permissions import (
    IsAuthenticated,
    IsAuthenticatedOrReadOnly,
)
from drf_spectacular.utils import extend_schema, OpenApiParameter

from rest_framework.permissions import AllowAny
from .permissions import (
    IsOwnerOrReadOnly,
    CanPublishPost,
    CanFeaturePost,
)

from django.shortcuts import get_object_or_404

from .models import Post, Like, Comment
from .serializers import PostSerializer, CommentSerializer
from .permissions import IsOwnerOrReadOnly, CanPublishPost



class PostViewSet(viewsets.ModelViewSet):

    queryset = Post.objects.all()
    serializer_class = PostSerializer

    # Search and Ordering
    filter_backends = [SearchFilter, OrderingFilter]

    search_fields = ["title", "content"]

    ordering_fields = ["created_at", "updated_at", "title"]

    ordering = ["-created_at"]

    # Permissions
    permission_classes = [
        IsAuthenticatedOrReadOnly,
        IsOwnerOrReadOnly,
    ]

    # Filter Posts by Author
    
    def get_queryset(self):
        user = self.request.user

        if user.is_authenticated:
            if user.has_perm("blog.can_publish_post"):
                queryset = Post.objects.all()
            else:
                queryset = Post.objects.filter(
                    models.Q(is_published=True) |
                    models.Q(author=user)
                )
        else:
            queryset = Post.objects.filter(is_published=True)

        author_id = self.request.query_params.get("author")
        if author_id:
            queryset = queryset.filter(author_id=author_id)

        return queryset
    
    
    # Create Post
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    # Like Post
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated]
    )
    def like(self, request, pk=None):

        post = self.get_object()

        like, created = Like.objects.get_or_create(
            user=request.user,
            post=post
        )

        if created:
            return Response(
                {"message": "Post liked successfully."},
                status=status.HTTP_201_CREATED
            )

        return Response(
            {"message": "You have already liked this post."},
            status=status.HTTP_200_OK
        )

        # Publish Post
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[CanPublishPost],
    )
    def publish(self, request, pk=None):

        post = self.get_object()

        post.is_published = True
        post.save(update_fields=["is_published"])

        serializer = self.get_serializer(post)

        return Response(
            {
                "message": "Post published successfully.",
                "post": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    # Unpublish Post
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[CanPublishPost],
    )
    def unpublish(self, request, pk=None):

        post = self.get_object()

        post.is_published = False
        post.save(update_fields=["is_published"])

        serializer = self.get_serializer(post)

        return Response(
            {
                "message": "Post unpublished successfully.",
                "post": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    # Feature Post
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[CanFeaturePost],
    )
    def feature(self, request, pk=None):

        post = self.get_object()

        post.is_featured = True
        post.save(update_fields=["is_featured"])

        serializer = self.get_serializer(post)

        return Response(
            {
                "message": "Post featured successfully.",
                "post": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    # Unfeature Post
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[CanFeaturePost],
    )
    def unfeature(self, request, pk=None):

        post = self.get_object()

        post.is_featured = False
        post.save(update_fields=["is_featured"])

        serializer = self.get_serializer(post)

        return Response(
            {
                "message": "Post unfeatured successfully.",
                "post": serializer.data,
            },
            status=status.HTTP_200_OK,
        )
    
    # Get Featured Posts
    @action(
        detail=False,
        methods=["get"],
        permission_classes=[AllowAny],
    )
    def featured(self, request):

        queryset = self.get_queryset().filter(is_featured=True)

        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)

        return Response(serializer.data)

    # Unlike Post
    @action(
        detail=True,
        methods=["delete"],
        permission_classes=[IsAuthenticated]
    )
    def unlike(self, request, pk=None):

        post = self.get_object()

        like = Like.objects.filter(
            user=request.user,
            post=post
        ).first()

        if like:
            like.delete()

            return Response(
                {"message": "Like removed successfully."},
                status=status.HTTP_200_OK
            )

        return Response(
            {"message": "You have not liked this post."},
            status=status.HTTP_404_NOT_FOUND
        )
    
    
    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="author",
                type=int,
                location=OpenApiParameter.QUERY,
                description="Filter posts by author user ID",
            )
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    


class CommentViewSet(viewsets.ModelViewSet):

    serializer_class = CommentSerializer

    permission_classes = [
        IsAuthenticated,
        IsOwnerOrReadOnly,
    ]

    # Get Comments for a Specific Post
    
    def get_queryset(self):
        post = get_object_or_404(
            Post,
            pk=self.kwargs["post_pk"],
        )

        user = self.request.user

        if (
            not post.is_published
            and post.author != user
            and not user.has_perm("blog.can_publish_post")
        ):
            return Comment.objects.none()

        return Comment.objects.filter(post=post)

    def perform_create(self, serializer):
        post = get_object_or_404(
            Post,
            pk=self.kwargs["post_pk"],
        )

        user = self.request.user

        if (
            not post.is_published
            and post.author != user
            and not user.has_perm("blog.can_publish_post")
        ):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied(
                "You cannot comment on an unpublished post."
            )

        serializer.save(
            user=user,
            post=post,
        )