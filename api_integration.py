# Mock API for smart meter integration
import random
from datetime import datetime
import json

class SmartMeterAPI:
    def __init__(self, meter_id):
        self.meter_id = meter_id
        self.consumption_data = []
        
    def get_current_consumption(self):
        """Mock current consumption reading"""
        return {
            'timestamp': datetime.now().isoformat(),
            'power_kw': random.uniform(1.5, 3.5),
            'voltage': 220,
            'current': random.uniform(5, 15),
            'meter_id': self.meter_id
        }
    
    def get_daily_consumption(self):
        """Mock daily consumption data"""
        hours = list(range(24))
        consumption = [random.uniform(0.5, 3.0) for _ in hours]
        return {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'hourly_data': dict(zip(hours, consumption)),
            'total_kwh': sum(consumption)
        }
    
    def send_alert(self, message, alert_type="warning"):
        """Send alert to user"""
        return {
            'status': 'success',
            'alert_id': random.randint(1000, 9999),
            'message': message,
            'type': alert_type,
            'timestamp': datetime.now().isoformat()
        }