from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from .models import Venue, Event, TicketType, Ticket
from .services import reserve_tickets, confirm_payment, release_all_expired_reservations

User = get_user_model()

class ShowUpTicketingTests(TestCase):
    def setUp(self):
        # Create users
        self.organizer = User.objects.create_user(
            username='org_user',
            email='org@example.com',
            password='password123',
            role=User.Role.ORGANIZER
        )
        self.attendee = User.objects.create_user(
            username='att_user',
            email='att@example.com',
            password='password123',
            role=User.Role.ATTENDEE
        )
        
        # Create Venue
        self.venue = Venue.objects.create(
            name='Standard Hall',
            address='123 Main Street',
            city='New York',
            capacity=50
        )
        
        # Create Event
        self.event = Event.objects.create(
            organizer=self.organizer,
            venue=self.venue,
            title='Tech Summit 2026',
            description='Annual tech gathering',
            start_time=timezone.now() + timedelta(days=5),
            end_time=timezone.now() + timedelta(days=5, hours=4),
            status=Event.Status.PUBLISHED
        )

    def test_user_roles(self):
        """Test User role properties."""
        self.assertTrue(self.organizer.is_organizer)
        self.assertFalse(self.organizer.is_attendee)
        self.assertTrue(self.attendee.is_attendee)
        self.assertFalse(self.attendee.is_organizer)

    def test_venue_capacity_constraint(self):
        """Test that ticket tier allocations cannot exceed venue capacity."""
        # Tier 1: 30 tickets
        tier1 = TicketType(
            event=self.event,
            name='VIP Pass',
            price=150.00,
            quantity=30
        )
        tier1.full_clean()
        tier1.save()

        # Tier 2: 30 tickets (Total 60 > Venue Capacity 50) -> Should fail validation
        tier2 = TicketType(
            event=self.event,
            name='General Admission',
            price=50.00,
            quantity=30
        )
        with self.assertRaises(ValidationError):
            tier2.full_clean()

    def test_ticket_reservation_and_cart_lock(self):
        """Test ticket reservation creates 10-minute lock."""
        tier = TicketType.objects.create(
            event=self.event,
            name='VIP',
            price=100.00,
            quantity=10
        )

        tickets = reserve_tickets(self.attendee, tier.id, quantity=2, hold_minutes=10)
        self.assertEqual(len(tickets), 2)
        
        for t in tickets:
            self.assertEqual(t.status, Ticket.Status.RESERVED)
            self.assertTrue(t.is_valid_reservation())
            self.assertFalse(t.is_expired())
            
        # Check remaining available
        self.assertEqual(tier.get_available_quantity(), 8)

    def test_reservation_expiration_release(self):
        """Test that expired reservations are automatically released back to pool."""
        tier = TicketType.objects.create(
            event=self.event,
            name='Early Bird',
            price=40.00,
            quantity=5
        )

        tickets = reserve_tickets(self.attendee, tier.id, quantity=5, hold_minutes=10)
        self.assertEqual(tier.get_available_quantity(), 0)

        # Manually backdate expiration to simulate 10 minutes passing
        past_time = timezone.now() - timedelta(minutes=1)
        Ticket.objects.filter(id__in=[t.id for t in tickets]).update(expires_at=past_time)

        # Run cleanup service
        released_count = release_all_expired_reservations()
        self.assertEqual(released_count, 5)

        # Available tickets should now be restored to full quantity
        self.assertEqual(tier.get_available_quantity(), 5)

    def test_oversell_prevention(self):
        """Test that tickets cannot be reserved beyond available quantity."""
        tier = TicketType.objects.create(
            event=self.event,
            name='Limited VIP',
            price=200.00,
            quantity=2
        )

        # Reserve all 2 tickets
        reserve_tickets(self.attendee, tier.id, quantity=2)

        # Attempt to reserve 1 more ticket -> Should fail with ValidationError
        with self.assertRaises(ValidationError):
            reserve_tickets(self.attendee, tier.id, quantity=1)

    def test_confirm_payment(self):
        """Test moving reserved ticket to paid status."""
        tier = TicketType.objects.create(
            event=self.event,
            name='Standard',
            price=75.00,
            quantity=10
        )

        tickets = reserve_tickets(self.attendee, tier.id, quantity=1)
        ticket = tickets[0]

        paid_tickets = confirm_payment(self.attendee, [ticket.id])
        self.assertEqual(len(paid_tickets), 1)
        
        updated_ticket = Ticket.objects.get(pk=ticket.id)
        self.assertEqual(updated_ticket.status, Ticket.Status.PAID)
        self.assertIsNotNone(updated_ticket.paid_at)

    def test_organizer_cannot_reserve_tickets(self):
        """Test that Organizers are blocked from reserving tickets via view."""
        tier = TicketType.objects.create(
            event=self.event,
            name='Test Pass',
            price=50.00,
            quantity=5
        )
        self.client.force_login(self.organizer)
        response = self.client.post(f'/reserve/{tier.id}/', {'quantity': 1})
        
        # Should redirect back to event detail with error message
        self.assertRedirects(response, f'/events/{self.event.id}/')
        self.assertEqual(Ticket.objects.count(), 0)

    def test_cancel_tickets(self):
        """Test cancelling active reservations."""
        tier = TicketType.objects.create(
            event=self.event,
            name='Cancel Test',
            price=30.00,
            quantity=5
        )
        tickets = reserve_tickets(self.attendee, tier.id, quantity=2)
        from .services import cancel_tickets
        count = cancel_tickets(self.attendee, [t.id for t in tickets])
        self.assertEqual(count, 2)
        self.assertEqual(tier.get_available_quantity(), 5)

    def test_confirm_payment_expired_ticket(self):
        """Test that confirming payment on an expired ticket raises ValidationError."""
        tier = TicketType.objects.create(
            event=self.event,
            name='Expired Payment Test',
            price=50.00,
            quantity=5
        )
        tickets = reserve_tickets(self.attendee, tier.id, quantity=1)
        ticket = tickets[0]
        Ticket.objects.filter(pk=ticket.id).update(expires_at=timezone.now() - timedelta(minutes=1))
        
        with self.assertRaises(ValidationError):
            confirm_payment(self.attendee, [ticket.id])

    def test_event_end_time_before_start_time_validation(self):
        """Test that Event.clean() raises ValidationError if end_time <= start_time."""
        invalid_event = Event(
            organizer=self.organizer,
            venue=self.venue,
            title='Invalid Time Event',
            description='Test',
            start_time=timezone.now() + timedelta(days=2),
            end_time=timezone.now() + timedelta(days=1),
            status=Event.Status.PUBLISHED
        )
        with self.assertRaises(ValidationError):
            invalid_event.full_clean()

    def test_reserve_tickets_invalid_quantity(self):
        """Test reserving tickets with invalid quantity < 1 raises ValidationError."""
        tier = TicketType.objects.create(
            event=self.event,
            name='Quantity Test',
            price=20.00,
            quantity=5
        )
        with self.assertRaises(ValidationError):
            reserve_tickets(self.attendee, tier.id, quantity=0)

    def test_organizer_dashboard_access(self):
        """Test organizer dashboard authorization."""
        # Attendee should be denied access and redirected
        self.client.force_login(self.attendee)
        response = self.client.get('/organizer/')
        self.assertRedirects(response, '/')

        # Organizer should be allowed access
        self.client.force_login(self.organizer)
        response = self.client.get('/organizer/')
        self.assertEqual(response.status_code, 200)

    def test_login_prevents_open_redirect(self):
        """Test that login view validates the 'next' parameter to prevent Open Redirects."""
        self.client.post('/login/', {
            'username': 'att_user',
            'password': 'password123',
            'next': 'https://malicious-external-site.com'
        })
        # Should redirect to default 'event_list' ('/') instead of external site
        response = self.client.post('/login/?next=https://malicious-external-site.com', {
            'username': 'att_user',
            'password': 'password123'
        })
        self.assertRedirects(response, '/')

    def test_confirm_payment_invalid_ticket_id_format(self):
        """Test that posting non-integer ticket IDs to confirm_payment does not cause HTTP 500."""
        self.client.force_login(self.attendee)
        response = self.client.post('/cart/pay/', {'ticket_ids': ['invalid_id']})
        self.assertRedirects(response, '/cart/')

    def test_cancel_reservation_invalid_ticket_id_format(self):
        """Test that posting non-integer ticket IDs to cancel_reservation does not cause HTTP 500."""
        self.client.force_login(self.attendee)
        response = self.client.post('/cart/cancel/', {'ticket_ids': ['invalid_id']})
        self.assertRedirects(response, '/cart/')


