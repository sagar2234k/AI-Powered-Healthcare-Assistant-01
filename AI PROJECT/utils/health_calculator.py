"""
Health calculation utilities for the AI Healthcare Assistant
"""
import math
from datetime import datetime, date

def calculate_bmi(weight_kg, height_cm):
    """Calculate BMI from weight and height"""
    if not weight_kg or not height_cm:
        return None
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)

def get_bmi_category(bmi):
    """Get BMI category based on WHO standards"""
    if bmi is None:
        return "Unknown"
    elif bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal weight"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"

def calculate_bmr(weight_kg, height_cm, age, gender='male'):
    """Calculate Basal Metabolic Rate using Mifflin-St Jeor Equation"""
    if not all([weight_kg, height_cm, age]):
        return None
    
    if gender.lower() == 'male':
        bmr = 88.362 + (13.397 * weight_kg) + (4.799 * height_cm) - (5.677 * age)
    else:
        bmr = 447.593 + (9.247 * weight_kg) + (3.098 * height_cm) - (4.330 * age)
    
    return round(bmr, 0)

def calculate_daily_calories(bmr, activity_level):
    """Calculate daily calorie needs based on activity level"""
    if not bmr:
        return None
    
    activity_multipliers = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'extra': 1.9
    }
    
    multiplier = activity_multipliers.get(activity_level, 1.55)
    return round(bmr * multiplier, 0)

def calculate_water_needs(weight_kg, activity_level='moderate'):
    """Calculate daily water needs in liters"""
    if not weight_kg:
        return 2.5  # Default recommendation
    
    base_water = weight_kg * 0.035  # 35ml per kg
    
    if activity_level in ['active', 'extra']:
        base_water *= 1.2  # 20% more for active people
    
    return round(base_water, 1)

def get_health_score(steps, water_intake, sleep_hours, stress_level):
    """Calculate overall health score (0-100)"""
    scores = []
    
    # Steps score (0-25 points)
    if steps >= 10000:
        step_score = 25
    elif steps >= 7500:
        step_score = 20
    elif steps >= 5000:
        step_score = 15
    elif steps >= 2500:
        step_score = 10
    else:
        step_score = max(0, steps / 100)
    scores.append(step_score)
    
    # Water score (0-25 points)
    if water_intake >= 2.5:
        water_score = 25
    elif water_intake >= 2.0:
        water_score = 20
    elif water_intake >= 1.5:
        water_score = 15
    else:
        water_score = max(0, water_intake * 10)
    scores.append(water_score)
    
    # Sleep score (0-25 points)
    if 7 <= sleep_hours <= 9:
        sleep_score = 25
    elif 6 <= sleep_hours <= 10:
        sleep_score = 20
    elif 5 <= sleep_hours <= 11:
        sleep_score = 15
    else:
        sleep_score = max(0, 25 - abs(sleep_hours - 8) * 3)
    scores.append(sleep_score)
    
    # Stress score (0-25 points, lower stress = higher score)
    stress_score = max(0, 25 - (stress_level - 1) * 3)
    scores.append(stress_score)
    
    return round(sum(scores), 1)

def get_health_recommendations(user_data, health_record):
    """Generate personalized health recommendations"""
    recommendations = []
    
    if not health_record:
        return ["Start tracking your daily health metrics to get personalized recommendations!"]
    
    # Steps recommendations
    if health_record.steps < 5000:
        recommendations.append("🚶‍♂️ Try to increase your daily steps. Start with a 10-minute walk!")
    elif health_record.steps < 8000:
        recommendations.append("👍 Good progress on steps! Aim for 10,000 steps daily.")
    
    # Water recommendations
    if health_record.water_intake < 2.0:
        recommendations.append("💧 Increase your water intake. Try setting hourly reminders!")
    
    # Sleep recommendations
    if health_record.sleep_hours < 7:
        recommendations.append("😴 Aim for 7-9 hours of sleep. Consider a consistent bedtime routine.")
    elif health_record.sleep_hours > 9:
        recommendations.append("⏰ You might be oversleeping. Try maintaining a regular sleep schedule.")
    
    # Stress recommendations
    if health_record.stress_level > 7:
        recommendations.append("🧘‍♀️ Your stress levels seem high. Try meditation or deep breathing exercises.")
    
    # BMI recommendations
    if user_data.weight and user_data.height:
        bmi = calculate_bmi(user_data.weight, user_data.height)
        if bmi and bmi > 25:
            recommendations.append("⚖️ Consider a balanced diet and regular exercise to maintain healthy weight.")
        elif bmi and bmi < 18.5:
            recommendations.append("🍎 Focus on nutritious, calorie-dense foods to reach a healthy weight.")
    
    if not recommendations:
        recommendations.append("🎉 Great job! You're maintaining healthy habits. Keep it up!")
    
    return recommendations[:3]  # Return top 3 recommendations
