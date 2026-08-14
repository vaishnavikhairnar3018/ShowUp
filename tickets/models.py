from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db.models import Sum, Min


class User(AbstractUser):
    class Role(models.TextChoices):
        ORGANIZER = "ORGANIZER", "Organizer"
        ATTENDEE = "ATTENDEE", "Attendee"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.ATTENDEE)

    @property
    def is_organizer(self):
        return self.role == self.Role.ORGANIZER or self.is_superuser

    @property
    def is_attendee(self):
        return self.role == self.Role.ATTENDEE or self.is_superuser


class Venue(models.Model):
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    capacity = models.PositiveIntegerField(
        help_text="Maximum physical capacity of the venue"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.city}) - Cap: {self.capacity}"


class Event(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PUBLISHED = "PUBLISHED", "Published"
        CANCELLED = "CANCELLED", "Cancelled"

    organizer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="organized_events"
    )
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name="events")
    title = models.CharField(max_length=255)
    description = models.TextField()
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def total_allocated_tickets(self):
        result = self.ticket_types.aggregate(total=Sum("quantity"))["total"]
        return result or 0

    def get_remaining_capacity(self):
        allocated = self.total_allocated_tickets()
        if self.venue:
            return max(0, self.venue.capacity - allocated)
        return 0

    def get_min_price(self):
        result = self.ticket_types.aggregate(min_price=Min("price"))["min_price"]
        return result

    def clean(self):
        super().clean()
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError({"end_time": "End time must be after start time."})

        if self.pk and self.venue:
            total_allocated = self.total_allocated_tickets()
            if total_allocated > self.venue.capacity:
                raise ValidationError(
                    f"Total ticket allocation ({total_allocated}) exceeds venue capacity ({self.venue.capacity})."
                )

    def __str__(self):
        return self.title


class TicketType(models.Model):
    event = models.ForeignKey(
        Event, on_delete=models.CASCADE, related_name="ticket_types"
    )
    name = models.CharField(
        max_length=100, help_text="e.g. VIP, General Admission, Early Bird"
    )
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(
        help_text="Total available tickets for this tier"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()
        if not self.event_id:
            return

        # Calculate sum of other ticket types for this event
        other_tiers = (
            self.event.ticket_types.exclude(pk=self.pk)
            if self.pk
            else self.event.ticket_types.all()
        )
        other_total = other_tiers.aggregate(total=Sum("quantity"))["total"] or 0
        new_total = other_total + (self.quantity or 0)

        if new_total > self.event.venue.capacity:
            raise ValidationError(
                f"Adding {self.quantity} tickets for '{self.name}' brings total event tickets to {new_total}, "
                f"which exceeds venue capacity of {self.event.venue.capacity}."
            )

    def get_active_reserved_count(self):
        """Counts tickets currently reserved and not yet expired."""
        now = timezone.now()
        return self.tickets.filter(
            status=Ticket.Status.RESERVED, expires_at__gt=now
        ).count()

    def get_paid_count(self):
        return self.tickets.filter(status=Ticket.Status.PAID).count()

    def get_available_quantity(self):
        """Available quantity = Total allocated - (Paid + Active Reserved)."""
        taken = self.get_paid_count() + self.get_active_reserved_count()
        return max(0, self.quantity - taken)

    def __str__(self):
        return f"{self.name} - ₹{self.price} ({self.event.title})"


class Ticket(models.Model):
    class Status(models.TextChoices):
        RESERVED = "reserved", "Reserved"
        PAID = "paid", "Paid"
        CANCELLED = "cancelled", "Cancelled"

    ticket_type = models.ForeignKey(
        TicketType, on_delete=models.CASCADE, related_name="tickets"
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tickets")
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.RESERVED
    )
    reserved_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid_reservation(self):
        return self.status == self.Status.RESERVED and timezone.now() < self.expires_at

    def is_expired(self):
        return self.status == self.Status.RESERVED and timezone.now() >= self.expires_at

    def __str__(self):
        return f"Ticket #{self.id} - {self.ticket_type.name} ({self.status})"
