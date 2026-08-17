from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Venue, Event, TicketType, Ticket
from .forms import UserRegisterForm, UserLoginForm, VenueForm, EventForm, TicketTypeForm
from .services import reserve_tickets, confirm_payment, cancel_tickets, release_all_expired_reservations

def organizer_required(view_func):
    """Decorator ensuring user is logged in and is an Organizer."""
    @login_required
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_organizer:
            messages.error(request, "Access restricted to Event Organizers.")
            return redirect('event_list')
        return view_func(request, *args, **kwargs)
    return _wrapped


def register_view(request):
    if request.user.is_authenticated:
        return redirect('event_list')
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to ShowUp, {user.username}! Your {user.get_role_display()} account has been created.")
            return redirect('event_list')
    else:
        form = UserRegisterForm()
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('event_list')
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            next_url = request.GET.get('next') or request.POST.get('next')
            if not next_url or not url_has_allowed_host_and_scheme(url=next_url, allowed_hosts={request.get_host()}):
                next_url = 'event_list'
            return redirect(next_url)
    else:
        form = UserLoginForm()
    return render(request, 'auth/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have logged out.")
    return redirect('event_list')


def event_list_view(request):
    release_all_expired_reservations()
    query = request.GET.get('q', '')
    city = request.GET.get('city', '')
    
    events = Event.objects.filter(status=Event.Status.PUBLISHED).select_related('venue', 'organizer')
    if query:
        events = events.filter(title__icontains=query)
    if city:
        events = events.filter(venue__city__icontains=city)
        
    cities = Venue.objects.values_list('city', flat=True).distinct()
    return render(request, 'events/list.html', {
        'events': events,
        'query': query,
        'selected_city': city,
        'cities': cities
    })


def event_detail_view(request, event_id):
    release_all_expired_reservations()
    event = get_object_or_404(Event.objects.select_related('venue', 'organizer'), pk=event_id)
    ticket_types = event.ticket_types.all()
    
    tiers_info = []
    for tier in ticket_types:
        avail = tier.get_available_quantity()
        tiers_info.append({
            'tier': tier,
            'available': avail,
            'is_sold_out': avail <= 0
        })
        
    return render(request, 'events/detail.html', {
        'event': event,
        'tiers_info': tiers_info,
        'now': timezone.now()
    })


@login_required
def reserve_tickets_view(request, tier_id):
    if request.method != 'POST':
        return redirect('event_list')
        
    ticket_type = get_object_or_404(TicketType.objects.select_related('event'), pk=tier_id)
    
    if request.user.is_organizer and not request.user.is_superuser:
        messages.error(request, "Event Organizers cannot book tickets. Please log in with an Attendee account.")
        return redirect('event_detail', event_id=ticket_type.event.id)

    try:
        quantity = int(request.POST.get('quantity', 1))
        if quantity < 1:
            raise ValidationError("Quantity must be at least 1.")
            
        tickets = reserve_tickets(user=request.user, ticket_type_id=ticket_type.id, quantity=quantity)
        messages.success(
            request, 
            f"Successfully reserved {len(tickets)} ticket(s) for '{ticket_type.name}'! "
            f"Your reservation is locked for 10 minutes."
        )
        return redirect('cart_checkout')
    except (ValidationError, ValueError) as e:
        msg = ", ".join(e.messages) if isinstance(e, ValidationError) and hasattr(e, 'messages') else str(e)
        messages.error(request, msg)
        return redirect('event_detail', event_id=ticket_type.event.id)


@login_required
def cart_checkout_view(request):
    release_all_expired_reservations()
    now = timezone.now()
    
    # Active reservations for user
    active_tickets = Ticket.objects.filter(
        user=request.user,
        status=Ticket.Status.RESERVED,
        expires_at__gt=now
    ).select_related('ticket_type__event__venue')
    
    total_amount = sum(t.ticket_type.price for t in active_tickets)
    
    return render(request, 'checkout/cart.html', {
        'tickets': active_tickets,
        'total_amount': total_amount,
        'now': now
    })


@login_required
def confirm_payment_view(request):
    if request.method == 'POST':
        ticket_ids = request.POST.getlist('ticket_ids')
        if not ticket_ids:
            messages.error(request, "No tickets selected for payment.")
            return redirect('cart_checkout')
            
        try:
            int_ids = [int(tid) for tid in ticket_ids]
            paid_tickets = confirm_payment(request.user, int_ids)
            messages.success(request, f"Payment confirmed! You have successfully purchased {len(paid_tickets)} ticket(s).")
            return redirect('my_tickets')
        except (ValidationError, ValueError) as e:
            msg = ", ".join(e.messages) if isinstance(e, ValidationError) and hasattr(e, 'messages') else "Invalid ticket selection."
            messages.error(request, msg)
            return redirect('cart_checkout')
            
    return redirect('cart_checkout')


@login_required
def cancel_reservation_view(request):
    if request.method == 'POST':
        ticket_ids = request.POST.getlist('ticket_ids')
        if ticket_ids:
            try:
                int_ids = [int(tid) for tid in ticket_ids]
                count = cancel_tickets(request.user, int_ids)
                messages.info(request, f"Cancelled {count} reservation(s).")
            except ValueError:
                messages.error(request, "Invalid ticket selection.")
    return redirect('cart_checkout')


@login_required
def my_tickets_view(request):
    release_all_expired_reservations()
    tickets = Ticket.objects.filter(user=request.user).select_related(
        'ticket_type__event__venue'
    ).order_by('-created_at')
    
    return render(request, 'tickets/my_tickets.html', {
        'tickets': tickets,
        'now': timezone.now()
    })


@organizer_required
def organizer_dashboard_view(request):
    venues = Venue.objects.all().order_by('name')
    events = Event.objects.filter(organizer=request.user).select_related('venue').prefetch_related('ticket_types')
    
    return render(request, 'organizer/dashboard.html', {
        'venues': venues,
        'events': events
    })


@organizer_required
def create_venue_view(request):
    if request.method == 'POST':
        form = VenueForm(request.POST)
        if form.is_valid():
            venue = form.save()
            messages.success(request, f"Venue '{venue.name}' (Capacity: {venue.capacity}) created successfully.")
            return redirect('organizer_dashboard')
    else:
        form = VenueForm()
    return render(request, 'organizer/venue_form.html', {'form': form})


@organizer_required
def create_event_view(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()
            messages.success(request, f"Event '{event.title}' created! Now add ticket tiers.")
            return redirect('organizer_dashboard')
    else:
        form = EventForm()
    return render(request, 'organizer/event_form.html', {'form': form})


@organizer_required
def add_ticket_tier_view(request, event_id):
    event = get_object_or_404(Event, pk=event_id, organizer=request.user)
    
    if request.method == 'POST':
        form = TicketTypeForm(request.POST)
        if form.is_valid():
            ticket_type = form.save(commit=False)
            ticket_type.event = event
            try:
                ticket_type.full_clean()
                ticket_type.save()
                messages.success(
                    request, 
                    f"Tier '{ticket_type.name}' ({ticket_type.quantity} tickets @ ₹{ticket_type.price}) added to '{event.title}'."
                )
                return redirect('organizer_dashboard')
            except ValidationError as e:
                form.add_error(None, e)
    else:
        form = TicketTypeForm()
        
    current_allocated = event.total_allocated_tickets()
    remaining_venue_cap = max(0, event.venue.capacity - current_allocated)
    
    return render(request, 'organizer/tier_form.html', {
        'form': form,
        'event': event,
        'current_allocated': current_allocated,
        'remaining_venue_cap': remaining_venue_cap
    })
