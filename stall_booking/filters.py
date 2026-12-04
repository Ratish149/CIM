import django_filters
from django.db.models import Q

from .models import ThematicRegistration


class ThematicRegistrationFilter(django_filters.FilterSet):
    """
    FilterSet for ThematicRegistration allowing searching and filtering
    by name, contact number, organization, and Opportunity Wall bazaar fields.
    """

    search = django_filters.CharFilter(
        method="filter_by_search",
        label="Search (name, contact number, organization, bazaar, headline)",
    )
    name = django_filters.CharFilter(
        field_name="name",
        lookup_expr="icontains",
        label="Name",
    )
    number = django_filters.CharFilter(
        field_name="contact",
        lookup_expr="icontains",
        label="Contact Number",
    )
    contact = django_filters.CharFilter(
        field_name="contact",
        lookup_expr="icontains",
        label="Contact Number",
    )
    organization = django_filters.CharFilter(
        field_name="organization",
        lookup_expr="icontains",
        label="Organization",
    )
    participant = django_filters.ChoiceFilter(
        field_name="participant",
        choices=ThematicRegistration.PARTICIPANT_TYPE_CHOICES,
        label="Participant Type",
    )
    status = django_filters.ChoiceFilter(
        field_name="status",
        choices=ThematicRegistration.STATUS_CHOICES,
        label="Status",
    )
    bazaar = django_filters.CharFilter(
        field_name="bazaar",
        lookup_expr="icontains",
        label="Bazaar key",
    )
    bazaar_name = django_filters.CharFilter(
        field_name="bazaar_name",
        lookup_expr="icontains",
        label="Bazaar name",
    )
    role = django_filters.CharFilter(
        field_name="role",
        lookup_expr="icontains",
        label="Bazaar role",
    )
    headline = django_filters.CharFilter(
        field_name="headline",
        lookup_expr="icontains",
        label="Opportunity headline",
    )

    class Meta:
        model = ThematicRegistration
        fields = [
            "search",
            "name",
            "number",
            "contact",
            "organization",
            "participant",
            "status",
            "bazaar",
            "bazaar_name",
            "role",
            "headline",
        ]

    def filter_by_search(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.filter(
            Q(name__icontains=value)
            | Q(contact__icontains=value)
            | Q(organization__icontains=value)
            | Q(bazaar__icontains=value)
            | Q(bazaar_name__icontains=value)
            | Q(headline__icontains=value)
            | Q(role__icontains=value)
        )
