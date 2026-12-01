from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction

User = get_user_model()

@transaction.atomic
def register_user(
    email,
    password,
    first_name,
    last_name,
    role=User.Role.CUSTOMER,
):
    email = email.strip().lower()

    if User.objects.filter(email=email).exists():
        raise ValidationError("User with this email already exists.")

    if role not in (User.Role.CUSTOMER, User.Role.SELLER):
        raise ValidationError("Invalid user role.")

    user = User.objects.create_user(
        username=email,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
        role=role,
    )

    return user


def get_user_by_id(user_id):
    return User.objects.get(id=user_id)


def get_user_by_email(email):
    return User.objects.get(email=email.strip().lower())


def get_users_by_role(role):
    return User.objects.filter(role=role)


@transaction.atomic
def update_user(user, **kwargs):
    allowed_fields = {
        "first_name",
        "last_name",
        "email",
    }

    for field, value in kwargs.items():
        if field not in allowed_fields:
            raise ValidationError(
                f"Updating this {field} is not allowed."
            )

        setattr(user, field, value)

    user.save()
    return user


def change_password(user, new_password):
    user.set_password(new_password)
    user.save(update_fields=["password"])
    return user


def deactivate_user(user):
    user.is_active = False
    user.save(update_fields=["is_active"])
    return user
