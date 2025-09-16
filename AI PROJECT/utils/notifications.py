"""
Notification utilities for health reminders
"""
from datetime import datetime, time
import json

class NotificationManager:
    def __init__(self):
        self.notification_types = {
            'water': {
                'icon': '💧',
                'title': 'Hydration Reminder',
                'default_message': 'Time to drink some water! Stay hydrated.'
            },
            'medication': {
                'icon': '💊',
                'title': 'Medication Reminder',
                'default_message': 'Don\'t forget to take your medication.'
            },
            'exercise': {
                'icon': '💪',
                'title': 'Exercise Reminder',
                'default_message': 'Time for some physical activity!'
            },
            'sleep': {
                'icon': '😴',
                'title': 'Sleep Reminder',
                'default_message': 'Consider winding down for better sleep.'
            },
            'meal': {
                'icon': '🍽️',
                'title': 'Meal Reminder',
                'default_message': 'Time for a healthy meal!'
            }
        }
    
    def create_notification(self, reminder_type, title, message=None, time_str=None):
        """Create a notification object"""
        type_info = self.notification_types.get(reminder_type, {})
        
        return {
            'type': reminder_type,
            'icon': type_info.get('icon', '⏰'),
            'title': title or type_info.get('title', 'Health Reminder'),
            'message': message or type_info.get('default_message', 'Health reminder'),
            'time': time_str,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_due_reminders(self, user_reminders, current_time=None):
        """Get reminders that are due now"""
        if not current_time:
            current_time = datetime.now().time()
        
        due_reminders = []
        
        for reminder in user_reminders:
            if reminder.is_active and self._is_reminder_due(reminder.time, current_time):
                notification = self.create_notification(
                    reminder.reminder_type,
                    reminder.title,
                    reminder.description,
                    reminder.time.strftime('%H:%M')
                )
                due_reminders.append(notification)
        
        return due_reminders
    
    def _is_reminder_due(self, reminder_time, current_time):
        """Check if a reminder is due (within 5 minutes)"""
        # Convert times to minutes for comparison
        reminder_minutes = reminder_time.hour * 60 + reminder_time.minute
        current_minutes = current_time.hour * 60 + current_time.minute
        
        # Check if current time is within 5 minutes of reminder time
        return abs(current_minutes - reminder_minutes) <= 5
    
    def generate_daily_summary(self, health_record, user):
        """Generate a daily health summary"""
        if not health_record:
            return "No health data recorded today. Start tracking to see your progress!"
        
        summary_parts = []
        
        # Steps summary
        if health_record.steps:
            if health_record.steps >= 10000:
                summary_parts.append(f"🎉 Excellent! You walked {health_record.steps:,} steps today!")
            elif health_record.steps >= 7500:
                summary_parts.append(f"👍 Good job! {health_record.steps:,} steps completed.")
            else:
                summary_parts.append(f"🚶‍♂️ You walked {health_record.steps:,} steps. Try to reach 10,000!")
        
        # Water summary
        if health_record.water_intake:
            if health_record.water_intake >= 2.5:
                summary_parts.append(f"💧 Great hydration! {health_record.water_intake}L of water.")
            else:
                summary_parts.append(f"💧 {health_record.water_intake}L water intake. Aim for 2.5L daily.")
        
        # Sleep summary
        if health_record.sleep_hours:
            if 7 <= health_record.sleep_hours <= 9:
                summary_parts.append(f"😴 Perfect sleep! {health_record.sleep_hours} hours.")
            else:
                summary_parts.append(f"😴 {health_record.sleep_hours} hours sleep. Aim for 7-9 hours.")
        
        return " ".join(summary_parts) if summary_parts else "Keep tracking your health metrics!"

# Health tips database
HEALTH_TIPS = {
    'water': [
        "💧 Drink a glass of water when you wake up to kickstart your metabolism.",
        "💧 Add lemon or cucumber to your water for extra flavor and nutrients.",
        "💧 Set hourly reminders to maintain consistent hydration throughout the day.",
        "💧 Drink water before meals to aid digestion and control appetite."
    ],
    'exercise': [
        "💪 Take the stairs instead of the elevator for quick cardio.",
        "💪 Do 10 push-ups or squats during TV commercial breaks.",
        "💪 Walk or bike to nearby destinations instead of driving.",
        "💪 Try a 7-minute high-intensity workout when short on time."
    ],
    'nutrition': [
        "🍎 Fill half your plate with vegetables at each meal.",
        "🥜 Include protein in every meal to maintain stable blood sugar.",
        "🍓 Choose colorful fruits and vegetables for maximum nutrients.",
        "🥗 Prepare healthy snacks in advance to avoid junk food."
    ],
    'sleep': [
        "😴 Keep your bedroom cool, dark, and quiet for better sleep quality.",
        "😴 Avoid screens 1 hour before bedtime to improve sleep onset.",
        "😴 Establish a consistent bedtime routine to signal your body it's time to rest.",
        "😴 Try reading or gentle stretching before bed instead of scrolling your phone."
    ],
    'stress': [
        "🧘‍♀️ Practice deep breathing: 4 counts in, hold for 4, exhale for 6.",
        "🧘‍♀️ Take a 5-minute walk outside to clear your mind and reduce stress.",
        "🧘‍♀️ Write down 3 things you're grateful for each day.",
        "🧘‍♀️ Try progressive muscle relaxation starting from your toes to your head."
    ]
}

def get_random_health_tip(category=None):
    """Get a random health tip from specified category or any category"""
    import random
    
    if category and category in HEALTH_TIPS:
        return random.choice(HEALTH_TIPS[category])
    else:
        all_tips = []
        for tips in HEALTH_TIPS.values():
            all_tips.extend(tips)
        return random.choice(all_tips)
