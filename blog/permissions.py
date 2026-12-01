
from rest_framework.permissions import BasePermission


class IsOwnerOrReadOnly(BasePermission):

    def has_object_permission(self, request, view, obj):

        if request.method in ["GET", "HEAD", "OPTIONS"]:
            return True

        owner = getattr(obj, "author", None)

        if owner is None:
            owner = getattr(obj, "user", None)

        return owner == request.user


class CanPublishPost(BasePermission):
    message = "You do not have permission to publish posts."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.has_perm("blog.can_publish_post")
        )
    
class CanFeaturePost(BasePermission):

    message = "You do not have permission to feature posts."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.has_perm("blog.can_feature_post")
        )
        

