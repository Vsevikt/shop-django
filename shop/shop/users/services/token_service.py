import uuid
import jwt

from datetime import datetime, timedelta, timezone

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError


User = get_user_model()

ALGORITHM = "HS256"

ACCESS_TOKEN_LIFETIME = timedelta(minutes=15)
REFRESH_TOKEN_LIFETIME = timedelta(days=7)


def create_token(user, token_type, lifetime):
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user.id),
        "type": token_type,
        "jti": str(uuid.uuid4()),
        "iat": now,
        "exp": now + lifetime,
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=ALGORITHM,
    )


def create_token_pair(user):
    return {
        "access": create_token(
            user,
            "access",
            ACCESS_TOKEN_LIFETIME,
        ),
        "refresh": create_token(
            user,
            "refresh",
            REFRESH_TOKEN_LIFETIME,
        ),
    }


def decode_token(token, expected_type):
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp", "iat", "jti", "type"]},
        )

        if payload["type"] != expected_type:
            raise ValidationError("Invalid token type.")

        return payload

    except jwt.InvalidTokenError:
        raise ValidationError("Invalid or expired token.")


def refresh_tokens(refresh_token):
    payload = decode_token(refresh_token, "refresh")

    try:
        user = User.objects.get(
            id=payload["sub"],
            is_active=True,
        )
    except User.DoesNotExist:
        raise ValidationError("User not found or account is deactivated.")

    return create_token_pair(user)


def authenticate_access_token(access_token):
    payload = decode_token(access_token, "access")

    try:
        return User.objects.get(
            id=payload["sub"],
            is_active=True,
        )
    except User.DoesNotExist:
        raise ValidationError("User not found or account is deactivated.")
