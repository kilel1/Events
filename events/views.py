from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Event, Registration
from django.utils import timezone

def event_list(request):
    events = Event.objects.all().order_by('date')
    return render(request, 'events/event_list.html', {'events': events})

@login_required
def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    is_registered = Registration.objects.filter(event=event, user=request.user).exists()
    registrations_count = Registration.objects.filter(event=event).count()
    
    return render(request, 'events/event_detail.html', {
        'event': event,
        'is_registered': is_registered,
        'registrations_count': registrations_count,
        'spots_remaining': event.max_participants - registrations_count
    })

@login_required
def register_for_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    
    # Check if user is already registered
    if Registration.objects.filter(event=event, user=request.user).exists():
        messages.warning(request, 'You are already registered for this event!')
        return redirect('event_detail', pk=pk)
    
    # Check if event is full
    registrations_count = Registration.objects.filter(event=event).count()
    if registrations_count >= event.max_participants:
        messages.error(request, 'This event is full!')
        return redirect('event_detail', pk=pk)
    
    # Create registration
    Registration.objects.create(event=event, user=request.user)
    messages.success(request, f'Successfully registered for {event.title}!')
    return redirect('event_detail', pk=pk)

@login_required
def user_registrations(request):
    registrations = Registration.objects.filter(user=request.user).select_related('event')
    return render(request, 'events/user_registrations.html', {'registrations': registrations})