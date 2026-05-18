# meds/sms_service.py

from django.conf import settings
from django.utils import timezone

def send_sms_reminder(phone_number, medication_name, dosage, scheduled_time):
    
    
    message = f"💊 MedReminder: Time to take {medication_name} - {dosage} at {scheduled_time}"
    
    print("=" * 60)
    print("📱 SMS REMINDER (DEMO MODE)")
    print("=" * 60)
    print(f"To: {phone_number}")
    print(f"Message: {message}")
    print(f"Time: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    print("💡 To enable real SMS, add API credentials in settings.py")
    print("=" * 60)
    
    # For demo purposes - always return success
    return {
        "status": "success",
        "message": "SMS printed to console (Demo Mode)",
        "demo": True
    }

# meds/sms_service.py
def send_sms_reminder(phone_number, message):
    # Changed to accept just phone_number and message
    print("=" * 60)
    print("📱 SMS REMINDER (DEMO MODE)")
    print("=" * 60)
    print(f"To: {phone_number}")
    print(f"Message: {message}")
    print(f"Time: {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    return {"status": "success", "demo": True}