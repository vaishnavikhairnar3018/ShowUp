from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from .models import TicketType, Ticket

def release_expired_reservations_for_type(ticket_type):
    """Marks any expired 'reserved' tickets for a specific ticket type as 'cancelled'."""
    now = timezone.now()
    Ticket.objects.filter(
        ticket_type=ticket_type,
        status=Ticket.Status.RESERVED,
        expires_at__lte=now
    ).update(status=Ticket.Status.CANCELLED)


def release_all_expired_reservations():
    """Global cleanup helper for expired reservations."""
    now = timezone.now()
    return Ticket.objects.filter(
        status=Ticket.Status.RESERVED,
        expires_at__lte=now
    ).update(status=Ticket.Status.CANCELLED)


@transaction.atomic
def reserve_tickets(user, ticket_type_id, quantity=1, hold_minutes=10):
    """
    Thread-safe reservation of tickets using select_for_update().
    Enforces 10-minute cart lock and prevents overselling.
    """
    if quantity < 1:
        raise ValidationError("Quantity must be at least 1.")
        
    now = timezone.now()
    
    # Acquire pessimistic lock on the TicketType row
    ticket_type = TicketType.objects.select_for_update().get(pk=ticket_type_id)
    
    # Auto-release expired reservations for this tier before counting
    release_expired_reservations_for_type(ticket_type)
    
    # Calculate currently active reserved + paid count
    active_reserved_count = Ticket.objects.filter(
        ticket_type=ticket_type,
        status=Ticket.Status.RESERVED,
        expires_at__gt=now
    ).count()
    
    paid_count = Ticket.objects.filter(
        ticket_type=ticket_type,
        status=Ticket.Status.PAID
    ).count()
    
    total_taken = active_reserved_count + paid_count
    available = ticket_type.quantity - total_taken
    
    if available < quantity:
        raise ValidationError(
            f"Only {max(0, available)} ticket(s) currently available for '{ticket_type.name}'. "
            f"Requested: {quantity}."
        )
    
    expires_at = now + timedelta(minutes=hold_minutes)
    created_tickets = []
    
    for _ in range(quantity):
        ticket = Ticket.objects.create(
            ticket_type=ticket_type,
            user=user,
            status=Ticket.Status.RESERVED,
            reserved_at=now,
            expires_at=expires_at
        )
        created_tickets.append(ticket)
        
    return created_tickets


@transaction.atomic
def confirm_payment(user, ticket_ids):
    """
    Confirms payment for reserved tickets held by the user.
    Moves status from 'reserved' to 'paid'.
    """
    now = timezone.now()
    tickets = list(Ticket.objects.select_for_update().filter(id__in=ticket_ids, user=user))
    
    if len(tickets) != len(ticket_ids):
        raise ValidationError("One or more selected tickets were not found or belong to another user.")
        
    paid_tickets = []
    for ticket in tickets:
        if ticket.status != Ticket.Status.RESERVED:
            raise ValidationError(f"Ticket #{ticket.id} is not in 'reserved' state.")
            
        if timezone.now() >= ticket.expires_at:
            ticket.status = Ticket.Status.CANCELLED
            ticket.save()
            raise ValidationError(f"Reservation for Ticket #{ticket.id} has expired (10-minute hold limit). Please re-reserve.")
            
        ticket.status = Ticket.Status.PAID
        ticket.paid_at = now
        ticket.save()
        paid_tickets.append(ticket)
        
    return paid_tickets


@transaction.atomic
def cancel_tickets(user, ticket_ids):
    """Cancels active reservations for the user."""
    tickets = Ticket.objects.select_for_update().filter(id__in=ticket_ids, user=user, status=Ticket.Status.RESERVED)
    updated_count = tickets.update(status=Ticket.Status.CANCELLED)
    return updated_count
