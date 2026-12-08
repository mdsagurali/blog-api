import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.utils import timezone
from .models import EmailVerificationOTP


OTP_EXPIRY_MINUTES = 5
OTP_RESEND_COOLDOWN_SECONDS = 60


def create_and_send_verification_otp(user):
    """Generate a secure OTP, store its hash, and email the OTP."""

    otp = f"{secrets.randbelow(1_000_000):06d}"
    now = timezone.now()

    EmailVerificationOTP.objects.update_or_create(
        user=user,
        defaults={
            "otp_hash": make_password(otp),
            "created_at": now,
            "last_sent_at": now,
            "expires_at": now + timedelta(
                minutes=OTP_EXPIRY_MINUTES
            ),
            "attempts": 0,
        },
    )

    sent = send_mail(
        subject="Verify Your Email Address",
        message=(
            f"Hello {user.username},\n\n"
            f"Your email verification code is: {otp}\n\n"
            f"This code will expire in {OTP_EXPIRY_MINUTES} minutes.\n"
            "If you did not register, please ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )

    if sent != 1:
        raise RuntimeError("Verification email could not be sent.")
