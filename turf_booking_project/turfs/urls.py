# turfs/urls.py
from django.urls import path
from . import views

app_name = 'turfs'

urlpatterns = [
    path('', views.turf_list, name='turf_list'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('turf/<slug:slug>/', views.turf_detail, name='turf_detail'),
    path('turf/<slug:slug>/review/', views.add_review, name='add_review'),
]