from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import CustomUser, File, Organization
from .serializers import (
    ChangePasswordByEmailSerializer,
    ConfirmPasswordResetSerializer,
    FileSerializer,
    OrganizationSerializer,
    RegisterSerializer,
    RequestPasswordResetSerializer,
    ResendPasswordResetCodeSerializer,
    UserSerializer,
    VerifyPasswordResetCodeSerializer,
)


class UserListCreateView(generics.ListCreateAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]


class UserRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        if self.request.method in ["PUT", "PATCH", "DELETE"]:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=["is_active"])


class UserSoftDeleteView(generics.DestroyAPIView):
    queryset = CustomUser.objects.filter(is_active=True)
    permission_classes = [permissions.IsAuthenticated]

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if not (request.user.is_staff or request.user.pk == instance.pk):
            return Response(
                {"detail": "You do not have permission to delete this user."},
                status=status.HTTP_403_FORBIDDEN,
            )
        self.perform_destroy(instance)
        return Response(
            {"detail": "User has been soft deleted successfully."},
            status=status.HTTP_200_OK,
        )

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=["is_active"])


class UserRegistrationView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        refresh["user_id"] = user.id
        refresh["first_name"] = user.first_name
        refresh["last_name"] = user.last_name
        refresh["email"] = user.email
        refresh["phone_number"] = user.phone_number
        refresh["address"] = user.address

        is_institute_verified = (
            getattr(user, "institute", None).is_verified
            if getattr(user, "institute", None)
            else False
        )
        refresh["is_institute_verified"] = is_institute_verified

        return Response(
            {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            },
            status=status.HTTP_201_CREATED,
        )


class UserLoginView(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        email = request.data.get("email")
        password = request.data.get("password")
        try:
            user = CustomUser.objects.get(email=email)
            if not user.is_active:
                return Response(
                    {"detail": "This account has been deactivated."},
                    status=status.HTTP_403_FORBIDDEN,
                )
            if not user.check_password(password):
                return Response(
                    {
                        "detail": "Invalid password",
                    },
                    status=status.HTTP_401_UNAUTHORIZED,
                )
        except CustomUser.DoesNotExist:
            return Response(
                {
                    "detail": f"User with this email {email} does not exist",
                },
                status=status.HTTP_404_NOT_FOUND,
            )
        refresh = RefreshToken.for_user(user)
        refresh["user_id"] = user.id
        refresh["first_name"] = user.first_name
        refresh["last_name"] = user.last_name
        refresh["email"] = user.email
        refresh["phone_number"] = user.phone_number
        refresh["address"] = user.address
        refresh["is_institute"] = user.has_institute
        institute = getattr(user, "institute", None)
        refresh["institute"] = institute.id if institute else None

        is_institute_verified = institute.is_verified if institute else False
        refresh["is_institute_verified"] = is_institute_verified

        return Response(
            {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            },
            status=status.HTTP_201_CREATED,
        )


class ChangePasswordByEmailView(generics.GenericAPIView):
    serializer_class = ChangePasswordByEmailSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "Password has been changed successfully."},
            status=status.HTTP_200_OK,
        )


class RequestPasswordResetCodeView(generics.GenericAPIView):
    serializer_class = RequestPasswordResetSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "Verification code has been sent to your email."},
            status=status.HTTP_200_OK,
        )


class ResendPasswordResetCodeView(generics.GenericAPIView):
    serializer_class = ResendPasswordResetCodeSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "Verification code has been resent to your email."},
            status=status.HTTP_200_OK,
        )


class VerifyPasswordResetCodeView(generics.GenericAPIView):
    serializer_class = VerifyPasswordResetCodeSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(
            {"detail": "Verification code is valid.", "valid": True},
            status=status.HTTP_200_OK,
        )


class ConfirmPasswordResetView(generics.GenericAPIView):
    serializer_class = ConfirmPasswordResetSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "Password has been reset successfully."},
            status=status.HTTP_200_OK,
        )


class FileListCreateView(generics.ListCreateAPIView):
    queryset = File.objects.all()
    serializer_class = FileSerializer
    # permission_classes = [permissions.IsAuthenticated]


class FileRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = File.objects.all()
    serializer_class = FileSerializer
    permission_classes = [permissions.IsAuthenticated]


class OrganizationListCreateView(generics.ListCreateAPIView):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    # permission_classes = [permissions.IsAuthenticated]


class OrganizationRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    permission_classes = [permissions.IsAuthenticated]
