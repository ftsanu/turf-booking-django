# bookings/models.py
from django.conf import settings
from django.db import models
from turfs.models import Turf

class Booking(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    turf = models.ForeignKey(
        Turf,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    total_price = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['turf', 'date', 'start_time'],
                condition=models.Q(status__in=['pending', 'confirmed']),
                name='unique_active_booking_slot'
            )
        ]

    def __str__(self):
        return f"{self.turf.name} | {self.date} ({self.start_time}-{self.end_time})"
