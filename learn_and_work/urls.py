from django.urls import path

from .views import (
    LearnAndWorkBookingDetailView,
    LearnAndWorkBookingListCreateView,
    SlotAvailabilityDetailView,
    SlotAvailabilityListCreateView,
    session_slots,
)

urlpatterns = [
    path(
        "bookings/",
        LearnAndWorkBookingListCreateView.as_view(),
        name="law-booking-list-create",
    ),
    path(
        "bookings/<int:pk>/",
        LearnAndWorkBookingDetailView.as_view(),
        name="law-booking-detail",
    ),
    path(
        "sessions/",
        session_slots,
        name="law-session-slots",
    ),
    path(
        "slot-availability/",
        SlotAvailabilityListCreateView.as_view(),
        name="law-slot-availability-list-create",
    ),
    path(
        "slot-availability/<int:pk>/",
        SlotAvailabilityDetailView.as_view(),
        name="law-slot-availability-detail",
    ),
]