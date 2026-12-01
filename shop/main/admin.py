from django.contrib import admin

import shop.products.models as product_module

admin.site.register(product_module.Product)
admin.site.register(product_module.Category)