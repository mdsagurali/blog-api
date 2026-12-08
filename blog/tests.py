
from datetime import timedelta

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
from rest_framework.test import APIClient
from rest_framework import response, status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Post, Like, Comment
from django.core import mail
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.tokens import default_token_generator




User = get_user_model()


class PostAPITestCase(TestCase):

    def setUp(self):
        self.client = APIClient()

        # Normal User
        self.user = User.objects.create_user(
            email="jerin@gmail.com",
            username="jerin",
            password="testpass123",
            is_active = True
        )

        # Editor User
        self.editor = User.objects.create_user(
            email="fahim@gmail.com",
            username="fahim",
            password="testpass123",
            is_active = True
        )

        # Editor Permissions
        publish_permission = Permission.objects.get(
            content_type__app_label="blog",
            codename="can_publish_post",
        )

        feature_permission = Permission.objects.get(
            content_type__app_label="blog",
            codename="can_feature_post",
        )

        self.editor.user_permissions.add(
            publish_permission,
            feature_permission,
        )

        # Published Post
        self.post = Post.objects.create(
            author=self.user,
            title="Test Post",
            content="Testing API",
            is_published=True,
        )

        # Unpublished Post
        self.unpublished_post = Post.objects.create(
            author=self.user,
            title="Unpublished Post",
            content="Private testing",
            is_published=False,
        )

        self.post_url = f"/api/blog/posts/{self.post.id}/"
        self.unpublished_url = (
            f"/api/blog/posts/{self.unpublished_post.id}/"
        )

    # Post CRUD Tests

    def test_post_list_public_access(self):
        response = self.client.get("/api/blog/posts/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )


    
    def test_anonymous_user_cannot_view_unpublished_post(self):
        response = self.client.get(self.unpublished_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_owner_can_view_own_unpublished_post(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(self.unpublished_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_other_user_cannot_view_unpublished_post(self):
        other_user = User.objects.create_user(
            email="otherdraft@gmail.com",
            username="otherdraft",
            password="testpass123",
        )

        self.client.force_authenticate(user=other_user)

        response = self.client.get(self.unpublished_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )
    
    
    
    
    
    def test_anonymous_user_cannot_create_post(self):
        response = self.client.post(
            "/api/blog/posts/",
            {
                "title": "Anonymous Post",
                "content": "Testing",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_authenticated_user_can_create_post(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/blog/posts/",
            {
                "title": "New Post",
                "content": "Created by user",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            response.data["author"],
            self.user.email,
        )

    def test_owner_can_update_post(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.patch(
            self.post_url,
            {"title": "Updated Post"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_other_user_cannot_update_post(self):
        other_user = User.objects.create_user(
            email="other@gmail.com",
            username="other",
            password="testpass123",
        )

        self.client.force_authenticate(user=other_user)

        response = self.client.patch(
            self.post_url,
            {"title": "Unauthorized Update"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_owner_can_delete_post(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.delete(self.post_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

    def test_other_user_cannot_delete_post(self):
        other_user = User.objects.create_user(
            email="other@gmail.com",
            username="other",
            password="testpass123",
        )

        self.client.force_authenticate(user=other_user)

        response = self.client.delete(self.post_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    # Publish and Unpublish Tests

    def test_editor_can_publish_post(self):
        self.client.force_authenticate(user=self.editor)

        response = self.client.post(
            f"/api/blog/posts/{self.unpublished_post.id}/publish/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.unpublished_post.refresh_from_db()

        self.assertTrue(
            self.unpublished_post.is_published
        )

    def test_normal_user_cannot_publish_post(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            f"/api/blog/posts/{self.post.id}/publish/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_editor_can_unpublish_post(self):
        self.client.force_authenticate(user=self.editor)

        response = self.client.post(
            f"/api/blog/posts/{self.post.id}/unpublish/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.post.refresh_from_db()

        self.assertFalse(
            self.post.is_published
        )

    # Feature and Unfeature Tests

    def test_editor_can_feature_post(self):
        self.client.force_authenticate(user=self.editor)

        response = self.client.post(
            f"/api/blog/posts/{self.post.id}/feature/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.post.refresh_from_db()

        self.assertTrue(
            self.post.is_featured
        )

    def test_normal_user_cannot_feature_post(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            f"/api/blog/posts/{self.post.id}/feature/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_editor_can_unfeature_post(self):
        self.client.force_authenticate(user=self.editor)

        self.post.is_featured = True
        self.post.save()

        response = self.client.post(
            f"/api/blog/posts/{self.post.id}/unfeature/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.post.refresh_from_db()

        self.assertFalse(
            self.post.is_featured
        )

    # Like Tests

    def test_user_can_like_post(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            f"/api/blog/posts/{self.post.id}/like/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertTrue(
            Like.objects.filter(
                user=self.user,
                post=self.post,
            ).exists()
        )

    def test_user_cannot_like_same_post_twice(self):
        self.client.force_authenticate(user=self.user)

        self.client.post(
            f"/api/blog/posts/{self.post.id}/like/"
        )

        response = self.client.post(
            f"/api/blog/posts/{self.post.id}/like/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            Like.objects.filter(
                user=self.user,
                post=self.post,
            ).count(),
            1,
        )

    # Unlike Tests

    def test_user_can_unlike_post(self):
        self.client.force_authenticate(user=self.user)

        Like.objects.create(
            user=self.user,
            post=self.post,
        )

        response = self.client.delete(
            f"/api/blog/posts/{self.post.id}/unlike/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertFalse(
            Like.objects.filter(
                user=self.user,
                post=self.post,
            ).exists()
        )

    def test_user_cannot_unlike_post_without_liking(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.delete(
            f"/api/blog/posts/{self.post.id}/unlike/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )
        
    def test_authenticated_user_can_create_comment(self):
        self.client.force_authenticate(user=self.user)

        url = f"/api/blog/posts/{self.post.id}/comments/"
        data = {"content": "This is a test comment."}

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(self.post.comments.count(), 1)

    
    def test_other_user_cannot_view_unpublished_post_comments(self):
        Comment.objects.create(
            user=self.user,
            post=self.unpublished_post,
            content="Private comment",
        )

        other_user = User.objects.create_user(
            email="commentother@gmail.com",
            username="commentother",
            password="testpass123",
        )
        self.client.force_authenticate(user=other_user)

        response = self.client.get(
            f"/api/blog/posts/{self.unpublished_post.id}/comments/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["results"], [])

    def test_other_user_cannot_comment_on_unpublished_post(self):
        other_user = User.objects.create_user(
            email="commentwriter@gmail.com",
            username="commentwriter",
            password="testpass123",
        )
        self.client.force_authenticate(user=other_user)

        response = self.client.post(
            f"/api/blog/posts/{self.unpublished_post.id}/comments/",
            {"content": "Unauthorized comment"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
    
    
    
    def test_anonymous_user_cannot_create_comment(self):
        url = f"/api/blog/posts/{self.post.id}/comments/"

        data = {
            "content": "Anonymous comment."
        }

        response = self.client.post(url, data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    
    def test_comment_owner_can_update_comment(self):
        comment = Comment.objects.create(
            user=self.user,
            post=self.post,
            content="Original comment"
            )

        self.client.force_authenticate(user=self.user)

        url = f"/api/blog/posts/{self.post.id}/comments/{comment.id}/"

        response = self.client.patch(
            url,
            {"content": "Updated comment"}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        comment.refresh_from_db()
        self.assertEqual(comment.content, "Updated comment")

    def test_comment_owner_can_delete_comment(self):
        comment = Comment.objects.create(
            user=self.user,
            post=self.post,
            content="Comment to delete"
        )

        self.client.force_authenticate(user=self.user)

        url = f"/api/blog/posts/{self.post.id}/comments/{comment.id}/"

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Comment.objects.filter(id=comment.id).exists()
        )
    
    def test_other_user_cannot_update_comment(self):
        comment = Comment.objects.create(
            user=self.user,
            post=self.post,
            content="Original comment"
        )

        self.client.force_authenticate(user=self.editor)

        url = f"/api/blog/posts/{self.post.id}/comments/{comment.id}/"

        response = self.client.patch(
            url,
            {"content": "Hacked comment"}
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        comment.refresh_from_db()
        self.assertEqual(comment.content, "Original comment")

    def test_other_user_cannot_delete_comment(self):
        comment = Comment.objects.create(
            user=self.user,
            post=self.post,
            content="Protected comment"
        )

        self.client.force_authenticate(user=self.editor)

        url = f"/api/blog/posts/{self.post.id}/comments/{comment.id}/"

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(
            Comment.objects.filter(id=comment.id).exists()
        )

    
    
    def test_empty_comment_is_not_allowed(self):
        self.client.force_authenticate(user=self.user)

        url = f"/api/blog/posts/{self.post.id}/comments/"

        response = self.client.post(
            url,
            {"content": ""}
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


    def test_empty_post_title_is_not_allowed(self):
        self.client.force_authenticate(user=self.user)

        data = {
            "title": "",
            "content": "Valid content"
        }

        response = self.client.post(
            "/api/blog/posts/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_empty_post_content_is_not_allowed(self):
        self.client.force_authenticate(user=self.user)

        data = {
            "title": "Valid title",
            "content": ""
        }

        response = self.client.post(
            "/api/blog/posts/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
    
    
    def test_user_can_search_posts_by_title(self):
        self.client.force_authenticate(user=self.user)

        url = f"/api/blog/posts/?search={self.post.title}"

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        post_ids = [
            item["id"] for item in response.data["results"]
        ]

        self.assertIn(self.post.id, post_ids)

        
    
    def test_user_can_order_posts_by_title(self):
        self.client.force_authenticate(user=self.user)

        Post.objects.create(
            author=self.user,
            title="Apple",
            content="Apple content",
            is_published=True
        )

        Post.objects.create(
            author=self.user,
            title="Banana",
            content="Banana content",
            is_published=True
        )

        url = "/api/blog/posts/?ordering=title"

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        titles = [
            item["title"] for item in response.data["results"]
        ]

        self.assertEqual(titles, sorted(titles))
        
    
    def test_post_list_pagination(self):
        self.client.force_authenticate(user=self.user)

        # Create 7 published posts
        for i in range(7):
            Post.objects.create(
                author=self.user,
                title=f"Pagination Post {i}",
                content=f"Content {i}",
                is_published=True
            )

        # First page
        response = self.client.get("/api/blog/posts/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # First page contains 5 posts
        self.assertEqual(
            len(response.data["results"]),
            5
        )

        # Next page exists
        self.assertIsNotNone(response.data["next"])

        # Second page
        next_page_url = response.data["next"]

        response_second_page = self.client.get(next_page_url)

        self.assertEqual(
            response_second_page.status_code,
            status.HTTP_200_OK
        )

        # Second page contains remaining 4 posts
        self.assertEqual(
            len(response_second_page.data["results"]),
            4
        )
        
    
    def test_user_can_filter_posts_by_author(self):
        self.client.force_authenticate(user=self.user)

        another_post = Post.objects.create(
            author=self.editor,
            title="Editor Post",
            content="Editor content",
            is_published=True
        )

        url = f"/api/blog/posts/?author={self.user.id}"

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        results = response.data["results"]

        for post in results:
            self.assertEqual(post["author"], self.user.email)

        post_ids = [post["id"] for post in results]

        self.assertNotIn(another_post.id, post_ids)
        
    
    def test_unauthenticated_user_cannot_access_profile(self):
        response = self.client.get("/api/auth/profile/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
    
    
    def test_authenticated_user_can_access_profile(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/auth/profile/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["email"],
            self.user.email
        )
    
    
    def test_user_can_login_and_receive_jwt_tokens(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "email": self.user.email,
                "password": "testpass123",
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
    
    
    def test_user_cannot_login_with_wrong_password(self):
        response = self.client.post(
            "/api/auth/login/",
            {
                "email": self.user.email,
                "password": "wrongpassword123",
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
    
    
    def test_user_cannot_access_profile_with_expired_access_token(self):
        refresh = RefreshToken.for_user(self.user)
        refresh["token_version"] = self.user.token_version
        access = refresh.access_token

        access.set_exp(lifetime=timedelta(seconds=-1))

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {str(access)}"
        )

        response = self.client.get("/api/auth/profile/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
    
    
    
        
        
    def test_user_cannot_access_profile_with_invalid_jwt_token(self):
        self.client.credentials(
            HTTP_AUTHORIZATION="Bearer invalid.jwt.token"
        )

        response = self.client.get("/api/auth/profile/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
    
    
    def test_user_can_refresh_access_token(self):
        refresh = RefreshToken.for_user(self.user)
        refresh["token_version"] = self.user.token_version

        response = self.client.post(
            "/api/auth/token/refresh/",
            {
                "refresh": str(refresh),
            },
            format="json",
        )
        
        
        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("access", response.data)
    
    
    def test_refresh_token_rotation_blacklists_old_token(self):
        refresh = RefreshToken.for_user(self.user)
        refresh["token_version"] = self.user.token_version

        old_refresh_token = str(refresh)

        response = self.client.post(
        "/api/auth/token/refresh/",
        {
            "refresh": old_refresh_token,
        },
        format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        # New access and refresh tokens should be returned
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        new_refresh_token = response.data["refresh"]

        # New refresh token must be different
        self.assertNotEqual(
            old_refresh_token,
            new_refresh_token,
        )

        # Old refresh token must no longer work
        old_token_response = self.client.post(
            "/api/auth/token/refresh/",
            {
                "refresh": old_refresh_token,
            },
            format="json",
        )

        self.assertEqual(
            old_token_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
    
    
    
    def test_user_cannot_refresh_with_invalid_token(self):
        response = self.client.post(
            "/api/auth/token/refresh/",
            {
                "refresh": "invalid.refresh.token",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        
    
    def test_access_token_is_invalidated_after_logout(self):
        refresh = RefreshToken.for_user(self.user)
        refresh["token_version"] = self.user.token_version

        access_token = str(refresh.access_token)

        self.client.force_authenticate(user=self.user)

        logout_response = self.client.post(
            "/api/auth/logout/",
            {"refresh": str(refresh)},
            format="json",
        )

        self.assertEqual(
            logout_response.status_code,
            status.HTTP_200_OK,
        )

        self.client.force_authenticate(user=None)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        profile_response = self.client.get(
            "/api/auth/profile/"
        )

        self.assertEqual(
            profile_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
    
    
        
    def test_user_can_logout_and_blacklist_refresh_token(self):
        refresh = RefreshToken.for_user(self.user)
        refresh["token_version"] = self.user.token_version

        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/auth/logout/",
            {
                "refresh": str(refresh),
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
    
    
    def test_user_cannot_logout_with_another_users_refresh_token(self):
        another_user = User.objects.create_user(
            email="another@gmail.com",
            username="another",
            password="testpass123",
            is_active=True,
        )

        refresh = RefreshToken.for_user(another_user)
        refresh["token_version"] = another_user.token_version

        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/auth/logout/",
            {
                "refresh": str(refresh),
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

        self.user.refresh_from_db()

        self.assertEqual(
            self.user.token_version,
            0,
        )
    


    def test_blacklisted_refresh_token_cannot_be_used(self):
        refresh = RefreshToken.for_user(self.user)
        refresh["token_version"] = self.user.token_version
        refresh_token = str(refresh)

        self.client.force_authenticate(user=self.user)

        # Logout
        logout_response = self.client.post(
            "/api/auth/logout/",
            {"refresh": refresh_token},
            format="json",
        )

        self.assertEqual(
            logout_response.status_code,
            status.HTTP_200_OK,
        )

        # Try to refresh using the blacklisted token
        refresh_response = self.client.post(
            "/api/auth/token/refresh/",
            {"refresh": refresh_token},
            format="json",
        )

        self.assertEqual(
            refresh_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
    
    
    
    
    def test_unauthenticated_user_cannot_logout(self):
        refresh = RefreshToken.for_user(self.user)

        response = self.client.post(
            "/api/auth/logout/",
            {
                "refresh": str(refresh),
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    
    def test_user_can_change_password(self):
        initial_token_version = self.user.token_version

        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/auth/change-password/",
            {
                "old_password": "testpass123",
                "new_password": "NewSecurePass123!",
                "confirm_password": "NewSecurePass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.user.refresh_from_db()

        self.assertTrue(
            self.user.check_password("NewSecurePass123!")
        )

        self.assertEqual(
            self.user.token_version,
            initial_token_version + 1,
        )


    def test_user_cannot_change_password_with_wrong_old_password(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/auth/change-password/",
            {
                "old_password": "wrongpassword123",
                "new_password": "NewSecurePass123!",
                "confirm_password": "NewSecurePass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertTrue(
            self.user.check_password("testpass123")
        )
        
        
        
    def test_user_cannot_change_password_with_mismatched_confirmation(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/auth/change-password/",
            {
                "old_password": "testpass123",
                "new_password": "NewSecurePass123!",
                "confirm_password": "DifferentPass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertTrue(
            self.user.check_password("testpass123")
        )
    
    
        
    def test_user_cannot_change_password_with_common_password(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/auth/change-password/",
            {
                "old_password": "testpass123",
                "new_password": "password123",
                "confirm_password": "password123",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertTrue(
            self.user.check_password("testpass123")
        )
    

        
    def test_unauthenticated_user_cannot_change_password(self):
        response = self.client.post(
            "/api/auth/change-password/",
            {
                "old_password": "testpass123",
                "new_password": "NewSecurePass123!",
                "confirm_password": "NewSecurePass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
    
    
    
    def test_user_can_request_password_reset(self):
        response = self.client.post(
            "/api/auth/password-reset/",
            {
                "email": self.user.email,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
        
        
    def test_password_reset_email_is_sent(self):
        response = self.client.post(
            "/api/auth/password-reset/",
            {
                "email": self.user.email,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(mail.outbox), 1)

        self.assertEqual(
            mail.outbox[0].subject,
            "Password Reset Request",
        )

        self.assertEqual(
            mail.outbox[0].to,
            [self.user.email],
        )
        self.assertIn(
            f"uid={self.user.pk}",
            mail.outbox[0].body,
        )

        self.assertIn(
            "token=",
            mail.outbox[0].body,
        )
    
    
    
    
    def test_user_can_reset_password_with_valid_token(self):
        initial_token_version = self.user.token_version
        token = default_token_generator.make_token(self.user)

        response = self.client.post(
            "/api/auth/password-reset/confirm/",
            {
                "uid": self.user.pk,
                "token": token,
                "new_password": "NewSecurePass123!",
                "confirm_password": "NewSecurePass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.user.refresh_from_db()

        self.assertTrue(
            self.user.check_password("NewSecurePass123!")
        )
        self.assertEqual(
            self.user.token_version,
            initial_token_version + 1,
        )
    
    
    def test_user_cannot_refresh_with_expired_token(self):
        refresh = RefreshToken.for_user(self.user)
        refresh["token_version"] = self.user.token_version
        # Expire the token manually
        refresh.set_exp(
            lifetime=timedelta(seconds=-1)
        )

        response = self.client.post(
            "/api/auth/token/refresh/",
            {
                "refresh": str(refresh),
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
    
    
    
    
    
    def test_user_cannot_reset_password_with_invalid_token(self):
        response = self.client.post(
            "/api/auth/password-reset/confirm/",
            {
                "uid": self.user.pk,
                "token": "invalid-token",
                "new_password": "NewSecurePass123!",
                "confirm_password": "NewSecurePass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertTrue(
            self.user.check_password("testpass123")
        )
        
        
        
    def test_user_cannot_reset_password_with_mismatched_confirmation(self):
        token = default_token_generator.make_token(self.user)

        response = self.client.post(
            "/api/auth/password-reset/confirm/",
            {
                "uid": self.user.pk,
                "token": token,
                "new_password": "NewSecurePass123!",
                "confirm_password": "DifferentPass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertTrue(
            self.user.check_password("testpass123")
        )
        
        
        
    def test_user_cannot_reset_password_with_nonexistent_uid(self):
        token = default_token_generator.make_token(self.user)

        response = self.client.post(
            "/api/auth/password-reset/confirm/",
            {
                "uid": 999999,
                "token": token,
                "new_password": "NewSecurePass123!",
                "confirm_password": "NewSecurePass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertTrue(
            self.user.check_password("testpass123")
        )
    
    
    def test_user_can_register_successfully(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "newuser@gmail.com",
                "username": "newuser",
                "first_name": "New",
                "last_name": "User",
                "password": "NewSecurePass123!",
                "password2": "NewSecurePass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertTrue(
            User.objects.filter(email="newuser@gmail.com").exists()
        )

        new_user = User.objects.get(email="newuser@gmail.com")

        self.assertTrue(
            new_user.check_password("NewSecurePass123!")
        )
    
    
    
    
    
    def test_user_cannot_register_with_mismatched_passwords(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "mismatch@gmail.com",
                "username": "mismatch",
                "first_name": "Test",
                "last_name": "User",
                "password": "NewSecurePass123!",
                "password2": "DifferentPass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            User.objects.filter(email="mismatch@gmail.com").exists()
        )
        
        
        
        
        
        
    
    def test_user_cannot_register_with_short_password(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "shortpass@gmail.com",
                "username": "shortpass",
                "first_name": "Short",
                "last_name": "Password",
                "password": "12345",
                "password2": "12345",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            User.objects.filter(email="shortpass@gmail.com").exists()
        )
    
    
    
    
    
    def test_user_cannot_register_with_duplicate_email(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": self.user.email,
                "username": "anotheruser",
                "first_name": "Another",
                "last_name": "User",
                "password": "NewSecurePass123!",
                "password2": "NewSecurePass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            User.objects.filter(email=self.user.email).count(),
            1,
        )
    
    
    
    
    def test_user_cannot_register_with_duplicate_username(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "another@gmail.com",
                "username": self.user.username,
                "first_name": "Another",
                "last_name": "User",
                "password": "NewSecurePass123!",
                "password2": "NewSecurePass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            User.objects.filter(email="another@gmail.com").exists()
        )
    
    
    
    
    def test_user_cannot_register_without_email(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "username": "noemail",
                "first_name": "No",
                "last_name": "Email",
                "password": "NewSecurePass123!",
                "password2": "NewSecurePass123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(
            User.objects.filter(username="noemail").exists()
        )
        
        
        
        
        
    def test_user_cannot_register_with_common_password(self):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": "common@example.com",
                "username": "commonuser",
                "password": "password123",
                "password2": "password123",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        
        
        
        
    def test_user_cannot_reset_password_with_common_password(self):
        response = self.client.post(
            "/api/auth/password-reset/confirm/",
            {
                "uid": self.user.id,
                "token": default_token_generator.make_token(self.user),
                "new_password": "password123",
                "confirm_password": "password123",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        
        
        
        
    
    
    
    def test_refresh_token_rejected_after_token_version_changes(self):
        refresh = RefreshToken.for_user(self.user)
        refresh["token_version"] = self.user.token_version
        refresh_token = str(refresh)

        # Increase token version without blacklisting refresh token
        self.user.token_version += 1
        self.user.save(update_fields=["token_version"])

        response = self.client.post(
            "/api/auth/token/refresh/",
            {"refresh": refresh_token},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
        
        
        
        
    