from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Venue, Event, TicketType, Ticket


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "role", "is_staff", "is_superuser")
    list_filter = ("role", "is_staff", "is_superuser")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("ShowUp Role Info", {"fields": ("role",)}),
    )


@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "capacity", "created_at")
    list_filter = ("city",)
    search_fields = ("name", "city", "address")


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "organizer", "venue", "status", "start_time", "end_time")
    list_filter = ("status", "venue__city")
    search_fields = ("title", "description", "venue__name")


@admin.register(TicketType)
class TicketTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "event", "price", "quantity", "created_at")
    list_filter = ("event",)
    search_fields = ("name", "event__title")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "ticket_type", "status", "reserved_at", "expires_at", "paid_at")
    list_filter = ("status", "ticket_type__event")
    search_fields = ("user__username", "ticket_type__name", "ticket_type__event__title")
