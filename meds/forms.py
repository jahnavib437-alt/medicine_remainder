# meds/forms.py
# meds/forms.py (FIXED)
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Medication, UserProfile

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=15, required=False, help_text="Optional for SMS reminders")
    
    class Meta:
        model = User
        fields = ['username', 'email', 'phone_number', 'password1', 'password2']
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email address is already registered.")
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Create user profile
            UserProfile.objects.create(
                user=user,
                phone_number=self.cleaned_data.get('phone_number', '')
            )
        return user

class MedicationForm(forms.ModelForm):
    reminder_time_1 = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}), 
        label='Reminder Time 1',
        required=True
    )
    reminder_time_2 = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}), 
        required=False, 
        label='Reminder Time 2 (Optional)'
    )
    reminder_time_3 = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}), 
        required=False, 
        label='Reminder Time 3 (Optional)'
    )
    
    class Meta:
        model = Medication
        fields = ['name', 'dosage', 'frequency', 'reminder_time_1', 'reminder_time_2', 'reminder_time_3']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Aspirin'}),
            'dosage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 500mg'}),
            'frequency': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        # Ensure at least one reminder time is provided
        if not cleaned_data.get('reminder_time_1'):
            raise forms.ValidationError("At least one reminder time is required.")
        return cleaned_data
    
    def save(self, commit=True):
        medication = super().save(commit=False)
        
        # Convert times to list of strings
        times = []
        if self.cleaned_data.get('reminder_time_1'):
            times.append(str(self.cleaned_data['reminder_time_1']))
        if self.cleaned_data.get('reminder_time_2'):
            times.append(str(self.cleaned_data['reminder_time_2']))
        if self.cleaned_data.get('reminder_time_3'):
            times.append(str(self.cleaned_data['reminder_time_3']))
        
        medication.reminder_times = times
        
        if commit:
            medication.save()
        return medication