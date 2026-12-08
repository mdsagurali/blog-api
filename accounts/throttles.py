from rest_framework.throttling import AnonRateThrottle


class ResendOTPMinuteThrottle(AnonRateThrottle):
    scope = "resend_otp_minute"


class ResendOTPHourThrottle(AnonRateThrottle):
    scope = "resend_otp_hour"