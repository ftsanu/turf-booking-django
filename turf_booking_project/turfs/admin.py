# turfs/admin.py
from django.contrib import admin
from .models import Turf, Review

@admin.register(Turf)
class TurfAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'price_per_hour', 'is_approved')
    list_filter = ('is_approved', 'location')
    search_fields = ('name', 'location', 'sports')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('turf', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'turf')

# Add to turfs/admin.py
from .models import Turf, Review, ContactMessage

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'name', 'email', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')