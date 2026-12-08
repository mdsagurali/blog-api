from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import User
from django.utils import timezone
from datetime import timedelta

from django.db import transaction
from .services import create_and_send_verification_otp
from django.contrib.auth.hashers import check_password
from .models import EmailVerificationOTP

from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.password_validation import validate_password

from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.settings import api_settings
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.exceptions import Throttled





User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8
    )

    password2 = serializers.CharField(
        write_only=True
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "password",
            "password2",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({
                "password": "Passwords do not match."
            })

        validate_password(attrs["password"])

        return attrs

    
    @transaction.atomic
    
    def create(self, validated_data):
        validated_data.pop("password2")

        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            is_active=False,
            **validated_data
        )

        create_and_send_verification_otp(user)

        return user



class UserProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
        ]

        read_only_fields = [
            "id",
            "email",
        ]



class ChangePasswordSerializer(serializers.Serializer):

    old_password = serializers.CharField(
        required=True,
        write_only=True
    )

    new_password = serializers.CharField(
        required=True,
        write_only=True,
        min_length=8
    )

    confirm_password = serializers.CharField(
        required=True,
        write_only=True
    )

    def validate_old_password(self, value):
        user = self.context["request"].user

        if not user.check_password(value):
            raise serializers.ValidationError(
                "Old password is incorrect."
            )

        return value

    def validate(self, attrs):
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )

        user = self.context["request"].user

        validate_password(attrs["new_password"], user=user)

        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user

        user.set_password(
            self.validated_data["new_password"]
        )

        user.token_version += 1
        user.save(update_fields=["password", "token_version"])

        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        from .models import User

        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("No account found with this email.")

        return value

    def save(self):
        from django.conf import settings
        from django.urls import reverse
        from django.contrib.auth import get_user_model

        User = get_user_model()
        email = self.validated_data["email"]
        user = User.objects.get(email=email)

        token = default_token_generator.make_token(user)

        reset_url = (
            f"{settings.FRONTEND_URL}/reset-password/"
            f"?uid={user.pk}&token={token}"
        )

        send_mail(
            subject="Password Reset Request",
            message=f"Use this link to reset your password:\n\n{reset_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
        )


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.IntegerField()
    token = serializers.CharField()
    new_password = serializers.CharField(min_length=8, write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        try:
            user = User.objects.get(pk=attrs["uid"])
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid reset link.")

        if not default_token_generator.check_token(user, attrs["token"]):
            raise serializers.ValidationError("Invalid or expired reset token.")

        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )

        validate_password(attrs["new_password"], user=user)

        attrs["user"] = user
        return attrs

    def save(self):
        user = self.validated_data["user"]
        user.set_password(self.validated_data["new_password"])

        user.token_version += 1
        user.save(update_fields=["password", "token_version"])
        
        return user


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    def validate(self, attrs):
        token = RefreshToken(attrs["refresh"])

        user_id = token.get(api_settings.USER_ID_CLAIM)

        request_user_id = getattr(
            self.context["request"].user,
            api_settings.USER_ID_FIELD,
        )

        if str(user_id) != str(request_user_id):
            raise AuthenticationFailed(
                "You can only logout with your own refresh token."
            )

        self.token = attrs["refresh"]
        return attrs

    def save(self, **kwargs):
        token = RefreshToken(self.token)
        token.blacklist()



class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):
        data = super().validate(attrs)

        if not self.user.is_active:
            raise AuthenticationFailed(
                "Please verify your email before logging in."
            )

        return data

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token["token_version"] = user.token_version

        return token
    
    
class CustomTokenRefreshSerializer(TokenRefreshSerializer):

    def validate(self, attrs):
        refresh = self.token_class(attrs["refresh"])

        user_id = refresh.get(api_settings.USER_ID_CLAIM)

        try:
            user = User.objects.get(
                **{api_settings.USER_ID_FIELD: user_id}
            )
        except User.DoesNotExist:
            raise AuthenticationFailed("User not found.")

        token_version = refresh.get("token_version")

        if token_version is None or token_version != user.token_version:
            raise AuthenticationFailed(
                "Refresh token has been invalidated. Please login again."
            )

        return super().validate(attrs)
    
    
class VerifyEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.CharField(min_length=6, max_length=6)

    
    def save(self):
        error = None

        with transaction.atomic():
            try:
                user = User.objects.select_for_update().get(
                    email=self.validated_data["email"]
                )
            except User.DoesNotExist:
                raise serializers.ValidationError({
                    "email": "Invalid email or verification code."
                })

            if user.is_active:
                raise serializers.ValidationError({
                    "email": "This email is already verified."
                })

            try:
                otp_record = EmailVerificationOTP.objects.select_for_update().get(
                    user=user
                )
            except EmailVerificationOTP.DoesNotExist:
                raise serializers.ValidationError({
                    "otp": "Verification code not found. Request a new code."
                })

            if otp_record.expires_at <= timezone.now():
                otp_record.delete()
                error = {
                    "otp": "Verification code has expired. Request a new code."
                }

            elif otp_record.attempts >= 5:
                error = {
                    "otp": "Too many incorrect attempts. Request a new code."
                }

            elif not check_password(
                self.validated_data["otp"],
                otp_record.otp_hash
            ):
                otp_record.attempts += 1
                otp_record.save(update_fields=["attempts"])

                error = {
                    "otp": "Invalid verification code."
                }

            else:
                user.is_active = True
                user.save(update_fields=["is_active"])
                otp_record.delete()

        if error:
            raise serializers.ValidationError(error)

        return user



class ResendVerificationOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()

    
    def save(self):
        email = self.validated_data["email"]

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return

        if user.is_active:
            return

        otp_record = EmailVerificationOTP.objects.filter(
            user=user
        ).first()

        if otp_record and otp_record.last_sent_at:
            cooldown_end = (
                otp_record.last_sent_at + timedelta(seconds=60)
            )

            if timezone.now() < cooldown_end:
                remaining_seconds = int(
                    (cooldown_end - timezone.now()).total_seconds()
                ) + 1

                raise Throttled(
                    wait=remaining_seconds,
                    detail=(
                        f"Please wait {remaining_seconds} seconds "
                        "before requesting a new code."
                    )
                )

        create_and_send_verification_otp(user)


