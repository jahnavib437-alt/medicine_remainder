# meds/models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid

class Medication(models.Model):#to set the how often the msg is taken
    FREQUENCY_CHOICES = [
        ('once', 'Once Daily'),
        ('twice', 'Twice Daily'),
        ('thrice', 'Thrice Daily'),
        ('custom', 'Custom'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)#when user is deleted automatically medicine deletes
    name = models.CharField(max_length=100)
    dosage = models.CharField(max_length=50)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    reminder_times = models.JSONField(default=list)  # Store multiple times
    start_date = models.DateField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.user.username}"

class DoseHistory(models.Model):#to display the dose history
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    medication = models.ForeignKey(Medication, on_delete=models.CASCADE)
    scheduled_time = models.DateTimeField()
    taken_time = models.DateTimeField(null=True, blank=True)
    is_taken = models.BooleanField(default=False)
    reminder_sent = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.medication.name} - {self.scheduled_time}"

class UserProfile(models.Model):# to display useer profile
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    sms_enabled = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.username} Profile"