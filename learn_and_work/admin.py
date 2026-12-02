from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import LearnAndWorkBooking, SlotAvailability


@admin.register(SlotAvailability)
class SlotAvailabilityAdmin(ModelAdmin):
    list_display = ["zone", "date", "time", "is_available", "updated_at"]
    list_filter = ["is_available", "zone", "date", "time"]
    list_editable = ["is_available"]
    search_fields = ["zone", "date", "time"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["date", "time", "zone"]


@admin.register(LearnAndWorkBooking)
class LearnAndWorkBookingAdmin(ModelAdmin):
    list_display = [
        "zone", "date", "time", "school", "grade",
        "teacher", "phone", "students", "created_at",
    ]
    list_filter = ["zone", "date", "time"]
    search_fields = ["school", "teacher", "phone", "email"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]
