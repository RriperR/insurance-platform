"""URL routes for accounts APIs."""

from django.urls import path

from apps.accounts.api.views import (
    LoginView,
    MeView,
    ProfileView,
    RegisterView,
    UserDetailView,
    UserListView,
    UserStatusView,
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("users/", UserListView.as_view(), name="users-list"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="users-detail"),
    path("users/<int:pk>/status/", UserStatusView.as_view(), name="users-status"),
]
