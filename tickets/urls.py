from django.urls import path
from . import views

urlpatterns = [
    # Event Discovery
    path('', views.event_list_view, name='event_list'),
    path('events/<int:event_id>/', views.event_detail_view, name='event_detail'),
    
    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Ticketing & Cart
    path('reserve/<int:tier_id>/', views.reserve_tickets_view, name='reserve_tickets'),
    path('cart/', views.cart_checkout_view, name='cart_checkout'),
    path('cart/pay/', views.confirm_payment_view, name='confirm_payment'),
    path('cart/cancel/', views.cancel_reservation_view, name='cancel_reservation'),
    path('my-tickets/', views.my_tickets_view, name='my_tickets'),
    
    # Organizer Portal
    path('organizer/', views.organizer_dashboard_view, name='organizer_dashboard'),
    path('organizer/venues/new/', views.create_venue_view, name='create_venue'),
    path('organizer/events/new/', views.create_event_view, name='create_event'),
    path('organizer/events/<int:event_id>/tiers/new/', views.add_ticket_tier_view, name='add_ticket_tier'),
]
