
from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

import shop.users.models as user_module


class LoginForm(forms.Form):
    email = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(attrs={
            "placeholder": "Email Address",
        }),
        error_messages={
            "required": "Email address is required.",
            "invalid": "Enter a valid email address.",
        },
    )

    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={
            "placeholder": "Password",
        }),
        error_messages={
            "required": "Password is required.",
        },
    )


class CustomerRegistrationForm(forms.ModelForm):
    password = forms.CharField(
        min_length=8,
        widget=forms.PasswordInput,
        label="Password",
        error_messages={
            "required": "Password is required.",
            "min_length": "Password must contain at least 8 characters.",
        },
    )

    password_confirm = forms.CharField(
        widget=forms.PasswordInput,
        label="Confirm Password",
        error_messages={
            "required": "Please confirm your password.",
        },
    )

    class Meta:
        model = user_module.User
        fields = [
            "first_name",
            "last_name",
            "phone_number",
            "email",
        ]

        error_messages = {
            "first_name": {
                "required": "First name is required.",
                "max_length": "First name cannot exceed 150 characters.",
            },
            "last_name": {
                "required": "Last name is required.",
                "max_length": "Last name cannot exceed 150 characters.",
            },
            "phone_number": {
                "max_length": "Phone number cannot exceed 20 characters.",
            },
            "email": {
                "required": "Email address is required.",
                "invalid": "Enter a valid email address.",
            },
        }

    def clean_first_name(self):
        first_name = self.cleaned_data["first_name"].strip()

        if len(first_name) < 2:
            raise ValidationError(
                "First name must contain at least 2 characters."
            )

        return first_name

    def clean_last_name(self):
        last_name = self.cleaned_data["last_name"].strip()

        if len(last_name) < 2:
            raise ValidationError(
                "Last name must contain at least 2 characters."
            )

        return last_name

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if user_module.User.objects.filter(
            email__iexact=email
        ).exists():
            raise ValidationError(
                "An account with this email address already exists."
            )

        if user_module.User.objects.filter(
            username__iexact=email
        ).exists():
            raise ValidationError(
                "This email address is already registered."
            )

        return email

    def clean_phone_number(self):
        phone = self.cleaned_data["phone_number"].strip()

        if not phone:
            return phone

        allowed_chars = "+-() "

        if not all(
            char.isdigit() or char in allowed_chars
            for char in phone
        ):
            raise ValidationError("Enter a valid phone number.")

        digits = "".join(
            char for char in phone if char.isdigit()
        )

        if len(digits) < 7:
            raise ValidationError(
                "Phone number must contain at least 7 digits."
            )

        return phone

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password:
            try:
                validate_password(
                    password,
                    user=user_module.User(
                        email=cleaned_data.get("email", ""),
                        first_name=cleaned_data.get("first_name", ""),
                        last_name=cleaned_data.get("last_name", ""),
                    ),
                )
            except ValidationError as error:
                self.add_error("password", error)

        if password and password_confirm and password != password_confirm:
            self.add_error(
                "password_confirm",
                "Passwords do not match."
            )

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)

        user.role = user_module.User.Role.CUSTOMER
        user.username = user.email
        user.set_password(self.cleaned_data["password"])

        if commit:
            user.save()

        return user


class SellerRegistrationForm(CustomerRegistrationForm):
    hire_date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
        required=False,
        label="Hire Date",
    )

    class Meta(CustomerRegistrationForm.Meta):
        fields = [
            "first_name",
            "last_name",
            "phone_number",
            "email",
            "hire_date",
            "position",
        ]

    def save(self, commit=True):
        user = super().save(commit=False)

        user.role = user_module.User.Role.SELLER

        if commit:
            user.save()

        return user
