from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    ChangePasswordByEmailView,
    ConfirmPasswordResetView,
    FileListCreateView,
    FileRetrieveUpdateDestroyView,
    OrganizationListCreateView,
    OrganizationRetrieveUpdateDestroyView,
    RequestPasswordResetCodeView,
    ResendPasswordResetCodeView,
    UserListCreateView,
    UserLoginView,
    UserRegistrationView,
    UserRetrieveUpdateDestroyView,
    UserSoftDeleteView,
    VerifyPasswordResetCodeView,
)

urlpatterns = [
    path("users/", UserListCreateView.as_view(), name="user-list-create"),
    path(
        "users/<int:pk>/",
        UserRetrieveUpdateDestroyView.as_view(),
        name="user-retrieve-update-destroy",
    ),
    path(
        "users/<int:pk>/delete/",
        UserSoftDeleteView.as_view(),
        name="user-soft-delete",
    ),
    path("register/", UserRegistrationView.as_view(), name="user-registration"),
    path("login/", UserLoginView.as_view(), name="user-login"),
    path(
        "change-password/",
        ChangePasswordByEmailView.as_view(),
        name="change-password-by-email",
    ),
    path(
        "password-reset/request/",
        RequestPasswordResetCodeView.as_view(),
        name="password-reset-request",
    ),
    path(
        "password-reset/resend/",
        ResendPasswordResetCodeView.as_view(),
        name="password-reset-resend",
    ),
    path(
        "password-reset/verify-code/",
        VerifyPasswordResetCodeView.as_view(),
        name="password-reset-verify-code",
    ),
    path(
        "password-reset/confirm/",
        ConfirmPasswordResetView.as_view(),
        name="password-reset-confirm",
    ),
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("files/", FileListCreateView.as_view(), name="file-list-create"),
    path(
        "files/<int:pk>/",
        FileRetrieveUpdateDestroyView.as_view(),
        name="file-retrieve-update-destroy",
    ),
    path(
        "organizations/",
        OrganizationListCreateView.as_view(),
        name="organization-list-create",
    ),
    path(
        "organizations/<int:pk>/",
        OrganizationRetrieveUpdateDestroyView.as_view(),
        name="organization-retrieve-update-destroy",
    ),
]
