# turfs/models.py
from django.conf import settings
from django.db import models
from django.utils.text import slugify

class Turf(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='turfs'
    )
    name = models.CharField(max_length=150)
    slug = models.SlugField(unique=True, blank=True)
    location = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    sports = models.CharField(max_length=200, help_text="e.g., Football, Box Cricket")
    price_per_hour = models.DecimalField(max_digits=8, decimal_places=2)
    opening_time = models.TimeField(default="06:00")
    closing_time = models.TimeField(default="23:00")
    image = models.ImageField(upload_to='turfs/', blank=True, null=True)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.location}"

# Add at the bottom of turfs/models.py
class Review(models.Model):
    RATING_CHOICES = [(i, f"{i} Star{'s' if i > 1 else ''}") for i in range(1, 6)]

    turf = models.ForeignKey(Turf, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['turf', 'user'], name='unique_user_turf_review')
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.turf.name} - {self.rating}/5 by {self.user.username}"



# Add at the bottom of turfs/models.py
class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.subject} — {self.name}"
        