"""
bookings/management/commands/seed_theatre.py

Management command to seed the database with sample data.
Usage: python manage.py seed_theatre
"""

import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from bookings.models import Theatre, Seat, Show, Booking, DeviceKey


class Command(BaseCommand):
    help = 'Seed database with sample theatre data for development/testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--rows', type=int, default=8,
            help='Number of seat rows (default: 8)'
        )
        parser.add_argument(
            '--cols', type=int, default=12,
            help='Seats per row (default: 12)'
        )

    def handle(self, *args, **options):
        rows = options['rows']
        cols = options['cols']
        self.stdout.write(self.style.HTTP_INFO('🎭 Seeding Theatre QR Authorization System...'))

        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@theatre.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('✅ Created superuser: admin / admin123'))

        # Create test users
        test_users = []
        for i in range(1, 6):
            user, _ = User.objects.get_or_create(
                username=f'user{i}',
                defaults={
                    'email': f'user{i}@example.com',
                    'first_name': f'Test{i}',
                    'last_name': 'User',
                }
            )
            user.set_password('pass1234')
            user.save()
            test_users.append(user)
        self.stdout.write(self.style.SUCCESS(f'✅ Created {len(test_users)} test users (pass: pass1234)'))

        # Create Theatre
        theatre, _ = Theatre.objects.get_or_create(
            name='Galaxy Grand Theatre',
            defaults={
                'total_rows': rows,
                'seats_per_row': cols,
                'address': '42 Cinema Boulevard, Mumbai — 400001',
            }
        )
        self.stdout.write(self.style.SUCCESS(f'✅ Theatre: {theatre.name}'))

        # Create Seats
        row_letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        seat_count = 0
        for r in range(rows):
            row_label = row_letters[r]
            for col in range(1, cols + 1):
                # Determine category
                if r < 2:
                    category = Seat.Category.VIP
                elif r < 4:
                    category = Seat.Category.PREMIUM
                else:
                    category = Seat.Category.REGULAR

                seat, created = Seat.objects.get_or_create(
                    theatre=theatre,
                    row_label=row_label,
                    seat_number=col,
                    defaults={'category': category, 'is_locked': True},
                )
                if created:
                    seat_count += 1
        self.stdout.write(self.style.SUCCESS(f'✅ Created {seat_count} seats'))

        # Create Shows
        now = timezone.now()
        shows_data = [
            ('Interstellar: IMAX Experience', now + timedelta(hours=2)),
            ('Dune: Part Three', now + timedelta(hours=5)),
            ('Inception Remastered', now + timedelta(days=1)),
        ]
        shows = []
        for movie_name, show_dt in shows_data:
            show, _ = Show.objects.get_or_create(
                theatre=theatre,
                movie_name=movie_name,
                defaults={'show_datetime': show_dt, 'is_active': True}
            )
            shows.append(show)
        self.stdout.write(self.style.SUCCESS(f'✅ Created {len(shows)} shows'))

        # Create Bookings for first show
        first_show = shows[0]
        seats_list = list(Seat.objects.filter(theatre=theatre)[:len(test_users)])
        for user, seat in zip(test_users, seats_list):
            if not Booking.objects.filter(show=first_show, seat=seat).exists():
                Booking.objects.create(user=user, show=first_show, seat=seat)
        self.stdout.write(self.style.SUCCESS(f'✅ Created {len(test_users)} bookings for "{first_show.movie_name}"'))

        # Create DeviceKeys for first 5 seats
        all_seats = list(Seat.objects.filter(theatre=theatre)[:10])
        for seat in all_seats:
            device_id = f"SEAT_{seat.row_label}{seat.seat_number}"
            DeviceKey.objects.get_or_create(
                device_id=device_id,
                defaults={'seat': seat, 'is_active': True},
            )
        self.stdout.write(self.style.SUCCESS(f'✅ Created device keys for {len(all_seats)} seats'))

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('═══════════════════════════════════════════'))
        self.stdout.write(self.style.SUCCESS('🎉 Seeding complete!'))
        self.stdout.write(f'   Admin: http://localhost:8000/admin/')
        self.stdout.write(f'   Dashboard: http://localhost:8000/')
        self.stdout.write(f'   Login: admin / admin123')
        self.stdout.write(f'   First Show ID: {first_show.id}')
        self.stdout.write(self.style.SUCCESS('═══════════════════════════════════════════'))
