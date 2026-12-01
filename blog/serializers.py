
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import Post, Like, Comment

class PostSerializer(serializers.ModelSerializer):

    author = serializers.StringRelatedField(read_only=True)
    likes_count = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            "id",
            "author",
            "title",
            "content",
            "is_published",
            "is_featured",
            "created_at",
            "updated_at",
            "likes_count",
            "comments_count",
        ]

        read_only_fields = [
            "id",
            "author",
            "is_published",
            "is_featured",
            "created_at",
            "updated_at",
            "likes_count",
            "comments_count",
        ]

    @extend_schema_field(serializers.IntegerField())
    def get_likes_count(self, obj):
        return obj.likes.count()

    @extend_schema_field(serializers.IntegerField())
    def get_comments_count(self, obj):
        return obj.comments.count()


class LikeSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Like
        fields = [
            "id",
            "user",
            "post",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "user",
            "created_at",
        ]


class CommentSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    post = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Comment
        fields = [
            "id",
            "user",
            "post",
            "content",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "user",
            "post",
            "created_at",
            "updated_at",
        ]
