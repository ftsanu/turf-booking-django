# owners/views.py
from datetime import datetime, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404
from turfs.models import Turf
from bookings.models import Booking
from .forms import TurfForm


def is_owner(user):
    return user.role == 'owner' or user.is_superuser


@login_required
def dashboard(request):
    if not is_owner(request.user):
        messages.error(request, 'Access denied. Turf Owner account required.')
        return redirect('turfs:turf_list')

    my_turfs = Turf.objects.filter(owner=request.user)
    incoming_bookings = Booking.objects.filter(
        turf__owner=request.user
    ).select_related('turf', 'user').order_by('-date', '-start_time')

    total_revenue = incoming_bookings.filter(status='confirmed').aggregate(
        total=Sum('total_price')
    )['total'] or 0

    return render(request, 'owners/dashboard.html', {
        'my_turfs': my_turfs,
        'incoming_bookings': incoming_bookings,
        'total_revenue': total_revenue,
    })


@login_required
def add_turf(request):
    if not is_owner(request.user):
        return redirect('turfs:turf_list')

    if request.method == 'POST':
        form = TurfForm(request.POST, request.FILES)
        if form.is_valid():
            turf = form.save(commit=False)
            turf.owner = request.user
            turf.save()
            messages.success(request, 'Turf submitted! It will go live once approved by an admin.')
            return redirect('owners:dashboard')
    else:
        form = TurfForm()

    return render(request, 'owners/add_turf.html', {'form': form, 'is_edit': False})


@login_required
def edit_turf(request, slug):
    if not is_owner(request.user):
        return redirect('turfs:turf_list')

    turf = get_object_or_404(Turf, slug=slug, owner=request.user)

    if request.method == 'POST':
        form = TurfForm(request.POST, request.FILES, instance=turf)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{turf.name}" has been updated.')
            return redirect('owners:dashboard')
    else:
        form = TurfForm(instance=turf)

    return render(request, 'owners/add_turf.html', {'form': form, 'is_edit': True, 'turf': turf})


@login_required
def manage_slots(request, slug):
    if not is_owner(request.user):
        return redirect('turfs:turf_list')

    turf = get_object_or_404(Turf, slug=slug, owner=request.user)
    today = datetime.now().date()

    date_str = request.GET.get('date') or request.POST.get('date')
    try:
        selected_date = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else today
    except ValueError:
        selected_date = today

    if request.method == 'POST':
        action = request.POST.get('action')
        start_time_str = request.POST.get('start_time')
        start_time = datetime.strptime(start_time_str, '%H:%M').time()

        if action == 'block':
            end_time = (datetime.combine(selected_date, start_time) + timedelta(hours=1)).time()
            try:
                Booking.objects.create(
                    user=request.user,
                    turf=turf,
                    date=selected_date,
                    start_time=start_time,
                    end_time=end_time,
                    total_price=0,  # Rs 0 marks it as an owner/offline block
                    status='confirmed',
                )
                messages.success(request, f'Slot {start_time_str} blocked.')
            except IntegrityError:
                messages.error(request, 'That slot is already booked or blocked.')

        elif action == 'unblock':
            Booking.objects.filter(
                turf=turf,
                date=selected_date,
                start_time=start_time,
                status__in=['pending', 'confirmed']
            ).update(status='cancelled')
            messages.success(request, f'Slot {start_time_str} is now available again.')

        return redirect(f"{request.path}?date={selected_date.strftime('%Y-%m-%d')}")

    # Map active bookings by start_time
    active_bookings = {
        b.start_time: b
        for b in Booking.objects.filter(
            turf=turf,
            date=selected_date,
            status__in=['pending', 'confirmed']
        ).select_related('user')
    }

    slots = []
    current = datetime.combine(selected_date, turf.opening_time)
    closing = datetime.combine(selected_date, turf.closing_time)

    while current + timedelta(hours=1) <= closing:
        slot_start = current.time()
        slot_end = (current + timedelta(hours=1)).time()
        booking = active_bookings.get(slot_start)
        slots.append({
            'start': slot_start,
            'end': slot_end,
            'booking': booking,
            'is_owner_block': booking is not None and booking.user == request.user and booking.total_price == 0,
        })
        current += timedelta(hours=1)

    return render(request, 'owners/manage_slots.html', {
        'turf': turf,
        'selected_date': selected_date,
        'today': today,
        'slots': slots,
    })
