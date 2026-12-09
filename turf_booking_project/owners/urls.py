# owners/urls.py
from django.urls import path
from . import views

app_name = 'owners'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-turf/', views.add_turf, name='add_turf'),
    path('edit-turf/<slug:slug>/', views.edit_turf, name='edit_turf'),
    path('turf/<slug:slug>/slots/', views.manage_slots, name='manage_slots'),
]