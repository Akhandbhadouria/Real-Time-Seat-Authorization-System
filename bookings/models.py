"""
bookings/models.py
"""

import io
import uuid
import qrcode
from django.db import models
from django.contrib.auth.models import User
from django.core.files import File


class Booking(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')

    # QR verification token (separate from the PK so the URL isn't guessable)
    qr_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    qr_image = models.ImageField(upload_to='qr_codes/', blank=True)

    # Movie info from TMDB
    tmdb_movie_id = models.IntegerField()
    movie_title = models.CharField(max_length=255)
    movie_poster_path = models.CharField(max_length=255, blank=True)
    movie_release_date = models.CharField(max_length=20, blank=True)

    # Seat info
    seat_row = models.CharField(max_length=2)
    seat_number = models.IntegerField()

    # Status
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('used', 'Used'),
        ('cancelled', 'Cancelled'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    booked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('tmdb_movie_id', 'seat_row', 'seat_number')

    def __str__(self):
        return f"{self.user.username} | {self.movie_title} | {self.seat_label}"

    @property
    def seat_label(self):
        return f"{self.seat_row}{self.seat_number}"

    def generate_qr(self):
        """Create a QR image encoding the qr_token and save to media."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        # The QR encodes just the token — the view validates it server-side
        qr.add_data(str(self.qr_token))
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)

        filename = f"qr_{self.id}.png"
        self.qr_image.save(filename, File(buffer), save=False)

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        super().save(*args, **kwargs)
        if is_new and not self.qr_image:
            self.generate_qr()
            # Update only the qr_image field to avoid recursion
            Booking.objects.filter(pk=self.pk).update(qr_image=self.qr_image.name)
