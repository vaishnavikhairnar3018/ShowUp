from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from tickets.models import Venue, Event, TicketType, Ticket

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds initial sample venues, events, and ticket tiers for ShowUp'

    def handle(self, *args, **options):
        # 1. Create Sample Users
        org_user, created = User.objects.get_or_create(
            username='organizer1',
            defaults={
                'email': 'organizer@showup.com',
                'role': User.Role.ORGANIZER
            }
        )
        if created:
            org_user.set_password('pass1234')
            org_user.save()

        att_user, created = User.objects.get_or_create(
            username='attendee1',
            defaults={
                'email': 'attendee@showup.com',
                'role': User.Role.ATTENDEE
            }
        )
        if created:
            att_user.set_password('pass1234')
            att_user.save()

        # 2. Create Venues
        venue1, _ = Venue.objects.get_or_create(
            name='Silicon Dome Arena',
            defaults={'address': '400 Innovation Way', 'city': 'San Francisco', 'capacity': 100}
        )

        venue2, _ = Venue.objects.get_or_create(
            name='Metropolitan Music Hall',
            defaults={'address': '789 Broadway Ave', 'city': 'New York', 'capacity': 50}
        )

        # 3. Create Events
        now = timezone.now()
        event1, _ = Event.objects.get_or_create(
            title='AI & Cloud Summit 2026',
            defaults={
                'organizer': org_user,
                'venue': venue1,
                'description': 'The premier gathering for AI engineers, system architects, and developers.',
                'start_time': now + timedelta(days=10),
                'end_time': now + timedelta(days=10, hours=8),
                'status': Event.Status.PUBLISHED
            }
        )

        event2, _ = Event.objects.get_or_create(
            title='Indie Music & Arts Fest',
            defaults={
                'organizer': org_user,
                'venue': venue2,
                'description': 'An evening of live indie rock, visual art installations, and organic food.',
                'start_time': now + timedelta(days=14),
                'end_time': now + timedelta(days=14, hours=5),
                'status': Event.Status.PUBLISHED
            }
        )

        # 4. Create Ticket Tiers
        TicketType.objects.get_or_create(
            event=event1,
            name='VIP All-Access',
            defaults={'price': 299.00, 'quantity': 30}
        )
        TicketType.objects.get_or_create(
            event=event1,
            name='General Admission',
            defaults={'price': 99.00, 'quantity': 70}
        )

        TicketType.objects.get_or_create(
            event=event2,
            name='VIP Stage Pass',
            defaults={'price': 120.00, 'quantity': 15}
        )
        TicketType.objects.get_or_create(
            event=event2,
            name='Early Bird Pass',
            defaults={'price': 45.00, 'quantity': 35}
        )

        self.stdout.write(self.style.SUCCESS("Successfully seeded ShowUp database with sample data!"))
