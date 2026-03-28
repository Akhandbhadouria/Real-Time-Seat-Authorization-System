import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Booking',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('qr_token', models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ('qr_image', models.ImageField(blank=True, upload_to='qr_codes/')),
                ('tmdb_movie_id', models.IntegerField()),
                ('movie_title', models.CharField(max_length=255)),
                ('movie_poster_path', models.CharField(blank=True, max_length=255)),
                ('movie_release_date', models.CharField(blank=True, max_length=20)),
                ('seat_row', models.CharField(max_length=2)),
                ('seat_number', models.IntegerField()),
                ('status', models.CharField(
                    choices=[('confirmed', 'Confirmed'), ('used', 'Used'), ('cancelled', 'Cancelled')],
                    default='confirmed',
                    max_length=20,
                )),
                ('booked_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='bookings',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'unique_together': {('tmdb_movie_id', 'seat_row', 'seat_number')},
            },
        ),
    ]
