from rest_framework import serializers

from .models import LearnAndWorkBooking, SlotAvailability


class SlotAvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = SlotAvailability
        fields = "__all__"
        read_only_fields = ["created_at", "updated_at"]


class LearnAndWorkBookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearnAndWorkBooking
        fields = "__all__"
        read_only_fields = ["created_at"]

    def validate(self, attrs):
        required = {
            "zone": "Zone is required.",
            "date": "Date is required.",
            "time": "Session time is required.",
            "school": "School or group name is required.",
            "grade": "Class or grade is required.",
            "teacher": "Teacher or contact person name is required.",
            "phone": "Mobile number is required.",
            "students": "Number of students is required.",
        }
        errors = {}
        for field, msg in required.items():
            if not str(attrs.get(field, "")).strip():
                errors[field] = msg
        if errors:
            raise serializers.ValidationError(errors)

        zone = attrs.get("zone") or getattr(self.instance, "zone", None)
        date = attrs.get("date") or getattr(self.instance, "date", None)
        time = attrs.get("time") or getattr(self.instance, "time", None)
        if zone and date and time:
            closed = SlotAvailability.objects.filter(
                zone=zone, date=date, time=time, is_available=False
            ).exists()
            if closed:
                raise serializers.ValidationError(
                    {"time": "This session slot is closed and cannot be booked."}
                )

        return attrs
