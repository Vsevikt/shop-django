from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),

    path("seller/register/", views.seller_register, name="seller_register"),
    path("seller/<uuid:user_id>/", views.seller_dashboard, name="seller_dashboard"),
    path("user/<uuid:user_id>/", views.user_profile, name="user_profile"),
]