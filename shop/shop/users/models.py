import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):

    class Role(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        SELLER = "seller", "Seller"

    class SellerPosition(models.TextChoices):
        SELLER = "seller", "Seller"
        SENIOR_SELLER = "senior_seller", "Senior Seller"
        SALES_MANAGER = "sales_manager", "Sales Manager"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    email = models.EmailField(
        unique=True,
        verbose_name="Email",
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True,
        default="",
        verbose_name="Phone Number",
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CUSTOMER,
        verbose_name="Role",
    )

    hire_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Hire Date",
    )

    position = models.CharField(
        max_length=30,
        choices=SellerPosition.choices,
        blank=True,
        default="",
        verbose_name="Position",
    )

    def save(self, *args, **kwargs):
        if self.role == self.Role.CUSTOMER:
            self.hire_date = None
            self.position = ""

        elif self.role == self.Role.SELLER:
            if not self.hire_date:
                self.hire_date = timezone.now().date()

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.role})"