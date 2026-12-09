# bookings/views.py
from datetime import datetime, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import render, get_object_or_404, redirect
from turfs.models import Turf
from .models import Booking

@login_required
def create_booking(request, slug):
    turf = get_object_or_404(Turf, slug=slug, is_approved=True)

    if request.method == 'POST':
        date_str = request.POST.get('date')
        start_time_str = request.POST.get('start_time')

        booking_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        start_time = datetime.strptime(start_time_str, '%H:%M').time()
        slot_dt = datetime.combine(booking_date, start_time)

        # Prevent booking slots in the past
        if slot_dt <= datetime.now():
            messages.error(request, 'You cannot book a time slot in the past.')
            return redirect('turfs:turf_detail', slug=slug)

        end_time = (slot_dt + timedelta(hours=1)).time()

        try:
            booking = Booking.objects.create(
                user=request.user,
                turf=turf,
                date=booking_date,
                start_time=start_time,
                end_time=end_time,
                total_price=turf.price_per_hour,
                status='confirmed',
            )
            return redirect('bookings:booking_success', booking_id=booking.id)
        except IntegrityError:
            messages.error(request, 'Sorry, that slot was just booked by someone else.')

    return redirect('turfs:turf_detail', slug=slug)

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if request.method == 'POST':
        slot_dt = datetime.combine(booking.date, booking.start_time)
        if booking.status == 'cancelled':
            messages.info(request, 'This booking is already cancelled.')
        elif slot_dt <= datetime.now():
            messages.error(request, 'Past bookings cannot be cancelled.')
        else:
            booking.status = 'cancelled'
            booking.save()
            messages.success(request, f'Booking #{booking.id} has been cancelled.')
    return redirect('bookings:my_bookings')

@login_required
def booking_success(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'bookings/booking_success.html', {'booking': booking})

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related('turf').order_by('-date', '-start_time')
    return render(request, 'bookings/my_bookings.html', {'bookings': bookings})