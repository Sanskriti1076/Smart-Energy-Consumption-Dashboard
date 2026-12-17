# Mock SMS/Email notification service
import smtplib
from email.mime.text import MIMEText
import requests

class NotificationService:
    def __init__(self):
        self.sms_gateway = "mock_sms_gateway"
        self.email_sender = "noreply@smartenergy.ai"
        
    def send_sms(self, phone_number, message):
        """Mock SMS sending"""
        print(f"[SMS] To {phone_number}: {message}")
        return {'status': 'sent', 'message_id': 'mock_sms_id'}
    
    def send_email(self, recipient, subject, body):
        """Mock email sending"""
        print(f"[EMAIL] To {recipient}: {subject}")
        print(f"Body: {body}")
        return {'status': 'sent', 'message_id': 'mock_email_id'}
    
    def send_peak_hour_alert(self, user_data, peak_hours):
        """Send peak hour alert"""
        message = f"⚡ Peak hours today: {peak_hours}. Avoid heavy appliance usage."
        if user_data.get('phone'):
            self.send_sms(user_data['phone'], message)
        if user_data.get('email'):
            self.send_email(user_data['email'], "Peak Hour Alert", message)
        return True