"""
bookings/dashboard_urls.py
"""

from django.urls import path
from . import dashboard_views

urlpatterns = [
    path('', dashboard_views.home_view, name='home'),
    path('login/', dashboard_views.login_view, name='login'),
    path('register/', dashboard_views.register_view, name='register'),
    path('logout/', dashboard_views.logout_view, name='logout'),
    path('book/', dashboard_views.book_ticket_view, name='book-ticket'),
    path('movies/', dashboard_views.movies_view, name='movies'),
    path('movies/<int:movie_id>/seats/', dashboard_views.seat_selection_view, name='seat-selection'),
    path('book/confirm/', dashboard_views.confirm_booking_view, name='confirm-booking'),
    path('book/confirmed/<uuid:booking_id>/', dashboard_views.booking_confirmed_view, name='booking-confirmed'),
    path('verify/', dashboard_views.verify_ticket_view, name='verify-ticket'),
    path('api/verify-qr/', dashboard_views.verify_qr_api, name='verify-qr-api'),
]
