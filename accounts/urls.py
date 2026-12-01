from django.urls import path

from .views import (
    RegisterAPIView,
    UserProfileAPIView,
    ChangePasswordAPIView,
    PasswordResetRequestAPIView,
    PasswordResetConfirmAPIView,
    LogoutAPIView,
    CustomTokenObtainPairView,
    CustomTokenRefreshView,
)


urlpatterns = [
    # User Registration
    path(
        "register/",
        RegisterAPIView.as_view(),
        name="register",
    ),

    # JWT Login
    path(
        "login/",
        CustomTokenObtainPairView.as_view(),
        name="login",
    ),

    # JWT Token Refresh
    path(
        "token/refresh/",
        CustomTokenRefreshView.as_view(),
        name="token_refresh",
    ),

    # User Profile
    path(
        "profile/",
        UserProfileAPIView.as_view(),
        name="profile",
    ),

    # Change Password
    path(
        "change-password/",
        ChangePasswordAPIView.as_view(),
        name="change_password",
    ),

    # Password Reset
    path(
        "password-reset/",
        PasswordResetRequestAPIView.as_view(),
        name="password_reset",
    ),

    # Password Reset Confirmation
    path(
        "password-reset/confirm/",
        PasswordResetConfirmAPIView.as_view(),
        name="password_reset_confirm",
    ),

    # User Logout
    path(
        "logout/",
        LogoutAPIView.as_view(),
        name="logout",
    ),
]