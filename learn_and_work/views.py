from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .filters import LearnAndWorkBookingFilter
from .models import (
    SESSION_TIMES,
    LearnAndWorkBooking,
    SlotAvailability,
)
from .serializers import (
    LearnAndWorkBookingSerializer,
    SlotAvailabilitySerializer,
)
from .utils import send_learn_and_work_emails


class LearnAndWorkBookingListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/learn-and-work/bookings/         — List all bookings (admin use)
    POST /api/learn-and-work/bookings/         — Submit a new booking request

    GET supports filtering via django-filter (zone, date, school, phone).
    POST is public — no authentication required.
    """
    queryset = LearnAndWorkBooking.objects.all()
    serializer_class = LearnAndWorkBookingSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = LearnAndWorkBookingFilter

    def get_permissions(self):
        if self.request.method == 'POST':
            return [AllowAny()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        send_learn_and_work_emails(serializer.instance)
        return Response(
            {
                "detail": "Booking request received. CIM will confirm by phone or email.",
                "id": serializer.instance.id,
                "zone": serializer.instance.zone,
                "date": serializer.instance.date,
                "time": serializer.instance.time,
                "school": serializer.instance.school,
            },
            status=status.HTTP_201_CREATED,
        )


class LearnAndWorkBookingDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/learn-and-work/bookings/<id>/  — Retrieve a booking
    PUT    /api/learn-and-work/bookings/<id>/  — Full update
    PATCH  /api/learn-and-work/bookings/<id>/  — Partial update
    DELETE /api/learn-and-work/bookings/<id>/  — Delete a booking
    """
    queryset = LearnAndWorkBooking.objects.all()
    serializer_class = LearnAndWorkBookingSerializer


class SlotAvailabilityListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/learn-and-work/slot-availability/  — List close/open overrides
    POST /api/learn-and-work/slot-availability/  — Close or reopen a slot
    """
    queryset = SlotAvailability.objects.all()
    serializer_class = SlotAvailabilitySerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["zone", "date", "time", "is_available"]


class SlotAvailabilityDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET/PUT/PATCH/DELETE /api/learn-and-work/slot-availability/<id>/
    """
    queryset = SlotAvailability.objects.all()
    serializer_class = SlotAvailabilitySerializer


@api_view(["GET"])
@permission_classes([AllowAny])
def session_slots(request):
    """
    GET /api/learn-and-work/sessions/?zone=...&date=...

    Returns the 3 fixed sessions for a zone+date with availability.
    Default is available; closed only when SlotAvailability.is_available=False.
    Also marks booked if a booking already exists for that slot.
    """
    zone = request.query_params.get("zone", "").strip()
    date = request.query_params.get("date", "").strip()
    if not zone or not date:
        return Response(
            {"detail": "Both zone and date query params are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    closed_times = set(
        SlotAvailability.objects.filter(
            zone=zone, date=date, is_available=False
        ).values_list("time", flat=True)
    )
    booked_times = set(
        LearnAndWorkBooking.objects.filter(zone=zone, date=date).values_list(
            "time", flat=True
        )
    )

    slots = []
    for code, time_label in SESSION_TIMES:
        is_closed = time_label in closed_times
        is_booked = time_label in booked_times
        available = not is_closed and not is_booked
        slots.append({
            "code": code,
            "session": f"SESSION {code}",
            "time": time_label,
            "capacity": "1 Group (15–20 students)",
            "is_available": available,
            "is_closed": is_closed,
            "is_booked": is_booked,
            "status": (
                "Closed" if is_closed
                else "Booked" if is_booked
                else "Available"
            ),
        })

    return Response({"zone": zone, "date": date, "slots": slots})
