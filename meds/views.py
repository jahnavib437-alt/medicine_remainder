from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.utils import timezone
from datetime import datetime
from .models import Medication, DoseHistory, UserProfile
from .forms import MedicationForm, UserRegisterForm
from .sms_service import send_sms_reminder


# ROOT PAGE
def home(request):
    """
    Root URL:
    - Logged in → dashboard
    - Not logged in → login page
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


# REGISTER
def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()

            # Auto-login after register
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)

            if user:
                login(request, user)
                messages.success(request, '💫 Your health journey starts now!')
                return redirect('dashboard')
    else:
        form = UserRegisterForm()

    return render(request, 'meds/register.html', {'form': form})


# DASHBOARD (PROTECTED)
@login_required(login_url='login')
def dashboard(request):
    today = timezone.now().date()

    medications = Medication.objects.filter(
        user=request.user
    ).order_by('-created_at')

    today_doses = []

    for med in medications.filter(is_active=True):
        for time_str in med.reminder_times:
            try:
                time_obj = (
                    datetime.strptime(time_str, '%H:%M').time()
                    if len(time_str) == 5
                    else datetime.strptime(time_str, '%H:%M:%S').time()
                )

                scheduled_time = timezone.make_aware(
                    datetime.combine(today, time_obj)
                )

                dose, _ = DoseHistory.objects.get_or_create(
                    user=request.user,
                    medication=med,
                    scheduled_time=scheduled_time,
                    defaults={'is_taken': False}
                )
                today_doses.append(dose)

            except ValueError:
                continue

    today_doses.sort(key=lambda x: x.scheduled_time)

    return render(request, 'meds/dashboard.html', {
        'medications': medications,
        'today_doses': today_doses,
        'current_time': timezone.now(),
    })


# ADD MEDICATION
@login_required(login_url='login')
def add_medication(request):
    if request.method == 'POST':
        form = MedicationForm(request.POST)
        if form.is_valid():
            medication = form.save(commit=False)
            medication.user = request.user
            medication.save()

            messages.success(request, f'✅ {medication.name} added successfully!')
            return redirect('dashboard')
    else:
        form = MedicationForm()

    return render(request, 'meds/add_med.html', {'form': form})


# DELETE MEDICATION
@login_required(login_url='login')
def delete_medication(request, med_id):
    medication = get_object_or_404(Medication, id=med_id, user=request.user)
    medication.delete()
    messages.success(request, f'✅ {medication.name} deleted successfully!')
    return redirect('dashboard')


# TOGGLE MEDICATION
@login_required(login_url='login')
def toggle_medication(request, med_id):
    medication = get_object_or_404(Medication, id=med_id, user=request.user)
    medication.is_active = not medication.is_active
    medication.save()

    status = "activated" if medication.is_active else "paused"
    messages.success(request, f'✅ {medication.name} {status} successfully!')
    return redirect('dashboard')


# MARK DOSE AS TAKEN
@login_required(login_url='login')
def mark_taken(request, med_id):
    medication = get_object_or_404(Medication, id=med_id, user=request.user)

    today = timezone.now().date()
    dose = DoseHistory.objects.filter(
        user=request.user,
        medication=medication,
        scheduled_time__date=today,
        is_taken=False
    ).order_by('scheduled_time').first()

    if dose:
        dose.is_taken = True
        dose.taken_time = timezone.now()
        dose.save()
        messages.success(request, f'✅ {medication.name} marked as taken!')
    else:
        messages.info(request, 'ℹ️ No pending doses for today.')

    return redirect('dashboard')


# TEST SMS
@login_required(login_url='login')
def test_sms(request):
    try:
        profile = UserProfile.objects.get(user=request.user)

        if not profile.phone_number:
            messages.warning(request, '📱 Add your phone number to test SMS')
            return redirect('dashboard')

        send_sms_reminder(
            profile.phone_number,
            "💊 Test from MEDICO: SMS system working!"
        )
        messages.success(request, '📱 Test SMS sent successfully!')

    except UserProfile.DoesNotExist:
        messages.error(request, '📱 User profile not found')

    return redirect('sms_demo')


# DEMO REMINDER
@login_required(login_url='login')
def demo_reminder(request):
    try:
        profile = UserProfile.objects.get(user=request.user)

        if not profile.phone_number:
            messages.warning(request, '📱 Add your phone number first')
            return redirect('dashboard')

        send_sms_reminder(
            profile.phone_number,
            "💊 Reminder: Take Aspirin 500mg at 08:00 AM"
        )
        messages.success(request, '⏰ Demo reminder sent!')

    except UserProfile.DoesNotExist:
        messages.error(request, '📱 User profile not found')

    return redirect('sms_demo')


# SMS DEMO PAGE
@login_required(login_url='login')
def sms_demo(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    return render(request, 'meds/sms_demo.html', {
        'phone_number': profile.phone_number if profile else None
    })
