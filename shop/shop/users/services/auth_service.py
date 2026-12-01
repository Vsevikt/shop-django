from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from .token_service import create_token_pair

User = get_user_model()

def login_user(email, password):
    try:
        user = User.objects.get(email=email.strip().lower())
    except User.DoesNotExist:
        raise ValidationError("Invalid email or password.")

    if not user.check_password(password):
        raise ValidationError("Invalid email or password.")

    if not user.is_active:
        raise ValidationError("Your account is deactivated.")

    tokens = create_token_pair(user)

    return {
        "user": user,
        "tokens": tokens,
    }
