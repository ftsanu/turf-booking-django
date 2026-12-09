# turfs/views.py
from datetime import datetime, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from django.shortcuts import render, get_object_or_404, redirect
from .models import Turf, Review
from bookings.models import Booking


def turf_list(request):
    query = request.GET.get('q', '')
    turfs = Turf.objects.filter(is_approved=True).annotate(avg_rating=Avg('reviews__rating'))
    if query:
        turfs = turfs.filter(location__icontains=query) | turfs.filter(name__icontains=query)
    return render(request, 'turfs/turf_list.html', {'turfs': turfs, 'query': query})


def turf_detail(request, slug):
    turf = get_object_or_404(Turf, slug=slug, is_approved=True)

    now = datetime.now()
    today = now.date()

    date_str = request.GET.get('date')
    try:
        selected_date = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else today
    except ValueError:
        selected_date = today

    booked_times = set(
        Booking.objects.filter(
            turf=turf,
            date=selected_date,
            status__in=['pending', 'confirmed']
        ).values_list('start_time', flat=True)
    )

    slots = []
    current = datetime.combine(selected_date, turf.opening_time)
    closing = datetime.combine(selected_date, turf.closing_time)

    while current + timedelta(hours=1) <= closing:
        slot_start = current.time()
        slot_end = (current + timedelta(hours=1)).time()
        slots.append({
            'start': slot_start,
            'end': slot_end,
            'is_booked': slot_start in booked_times,
            'is_past': current <= now,
        })
        current += timedelta(hours=1)

    reviews = turf.reviews.select_related('user').all()
    avg_rating = reviews.aggregate(avg=Avg('rating'))['avg']

    can_review = False
    user_review = None
    if request.user.is_authenticated:
        can_review = Booking.objects.filter(
            turf=turf, user=request.user, status='confirmed'
        ).exists()
        user_review = reviews.filter(user=request.user).first()

    return render(request, 'turfs/turf_detail.html', {
        'turf': turf,
        'selected_date': selected_date,
        'today': today,
        'slots': slots,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'can_review': can_review,
        'user_review': user_review,
    })


@login_required
def add_review(request, slug):
    turf = get_object_or_404(Turf, slug=slug, is_approved=True)

    if request.method == 'POST':
        has_booked = Booking.objects.filter(
            turf=turf, user=request.user, status='confirmed'
        ).exists()
        if not has_booked:
            messages.error(request, 'You can only review turfs you have booked.')
            return redirect('turfs:turf_detail', slug=slug)

        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '').strip()

        Review.objects.update_or_create(
            turf=turf,
            user=request.user,
            defaults={'rating': rating, 'comment': comment}
        )
        messages.success(request, 'Your review has been saved!')

    return redirect('turfs:turf_detail', slug=slug)

# Add at the bottom of turfs/views.py
def about(request):
    return render(request, 'turfs/about.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if name and email and subject and message:
            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message,
            )
            messages.success(request, 'Thanks for reaching out! We have received your message.')
            return redirect('turfs:contact')
        else:
            messages.error(request, 'Please fill in all fields.')

    return render(request, 'turfs/contact.html')