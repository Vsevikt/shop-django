
from django import forms

import shop.products.models as product_module


class ProductForm(forms.ModelForm):

    class Meta:
        model = product_module.Product
        fields = [
            "title",
            "category",
            "price",
            "quantity",
            "available",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Enter product title",
            }),
            "category": forms.Select(),
            "price": forms.NumberInput(attrs={
                "placeholder": "0.00",
                "step": "0.01",
                "min": "0.01",
            }),
            "quantity": forms.NumberInput(attrs={
                "placeholder": "Enter quantity",
                "min": "0",
            }),
            "available": forms.CheckboxInput(),
        }

        error_messages = {
            "title": {
                "required": "Product title is required.",
            },
            "category": {
                "required": "Please select a category.",
            },
            "price": {
                "required": "Product price is required.",
                "invalid": "Enter a valid price.",
            },
            "quantity": {
                "required": "Product quantity is required.",
                "invalid": "Enter a valid quantity.",
            },
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()

        if len(title) < 2:
            raise forms.ValidationError(
                "Product title must contain at least 2 characters."
            )

        return title

    def clean_price(self):
        price = self.cleaned_data["price"]

        if price <= 0:
            raise forms.ValidationError(
                "Product price must be greater than zero."
            )

        return price

    def clean_quantity(self):
        quantity = self.cleaned_data["quantity"]

        if quantity < 0:
            raise forms.ValidationError(
                "Product quantity cannot be negative."
            )

        return quantity
