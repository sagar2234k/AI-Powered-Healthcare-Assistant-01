from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import openai
import json
from utils.health_calculator import calculate_bmi, get_health_score, get_health_recommendations
from utils.notifications import NotificationManager, get_random_health_tip

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///healthcare_assistant.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# OpenAI configuration
openai.api_key = os.getenv('OPENAI_API_KEY')

# Initialize notification manager
notification_manager = NotificationManager()

# User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Health profile
    age = db.Column(db.Integer)
    weight = db.Column(db.Float)
    height = db.Column(db.Float)
    activity_level = db.Column(db.String(20), default='moderate')
    
    # Relationships
    health_records = db.relationship('HealthRecord', backref='user', lazy=True)
    reminders = db.relationship('Reminder', backref='user', lazy=True)

class HealthRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow().date)
    
    # Daily metrics
    steps = db.Column(db.Integer, default=0)
    calories_consumed = db.Column(db.Integer, default=0)
    calories_burned = db.Column(db.Integer, default=0)
    water_intake = db.Column(db.Float, default=0)  # in liters
    sleep_hours = db.Column(db.Float, default=0)
    stress_level = db.Column(db.Integer, default=5)  # 1-10 scale
    
    # Meals
    breakfast = db.Column(db.Text)
    lunch = db.Column(db.Text)
    dinner = db.Column(db.Text)
    snacks = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Reminder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    reminder_type = db.Column(db.String(20), nullable=False)  # water, medication, exercise, sleep
    time = db.Column(db.Time, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        if User.query.filter_by(username=username).first():
            return jsonify({'success': False, 'message': 'Username already exists'})
        
        if User.query.filter_by(email=email).first():
            return jsonify({'success': False, 'message': 'Email already registered'})
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        return jsonify({'success': True, 'message': 'Registration successful'})
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return jsonify({'success': True, 'message': 'Login successful'})
        else:
            return jsonify({'success': False, 'message': 'Invalid username or password'})
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get today's health record
    today = datetime.utcnow().date()
    health_record = HealthRecord.query.filter_by(user_id=current_user.id, date=today).first()
    
    if not health_record:
        health_record = HealthRecord(user_id=current_user.id, date=today)
        db.session.add(health_record)
        db.session.commit()
    
    # Get recent health records for charts
    recent_records = HealthRecord.query.filter_by(user_id=current_user.id)\
        .filter(HealthRecord.date >= today - timedelta(days=7))\
        .order_by(HealthRecord.date.desc()).all()
    
    return render_template('dashboard.html', 
                         health_record=health_record, 
                         recent_records=recent_records)

@app.route('/api/health-data', methods=['POST'])
@login_required
def update_health_data():
    data = request.get_json()
    today = datetime.utcnow().date()
    
    health_record = HealthRecord.query.filter_by(user_id=current_user.id, date=today).first()
    if not health_record:
        health_record = HealthRecord(user_id=current_user.id, date=today)
        db.session.add(health_record)
    
    # Update fields
    for field in ['steps', 'calories_consumed', 'calories_burned', 'water_intake', 'sleep_hours', 'stress_level']:
        if field in data:
            setattr(health_record, field, data[field])
    
    for meal in ['breakfast', 'lunch', 'dinner', 'snacks']:
        if meal in data:
            setattr(health_record, meal, data[meal])
    
    db.session.commit()
    return jsonify({'success': True, 'message': 'Health data updated successfully'})

@app.route('/api/ai-chat', methods=['POST'])
@login_required
def ai_chat():
    data = request.get_json()
    user_message = data.get('message', '')
    
    if not openai.api_key:
        return jsonify({
            'success': False, 
            'message': 'AI service not configured. Please add your OpenAI API key.'
        })
    
    try:
        # Get user's health context
        today = datetime.utcnow().date()
        health_record = HealthRecord.query.filter_by(user_id=current_user.id, date=today).first()
        
        context = f"""You are a helpful AI healthcare assistant. The user is {current_user.username}.
        Today's health data: Steps: {health_record.steps if health_record else 0}, 
        Water: {health_record.water_intake if health_record else 0}L, 
        Sleep: {health_record.sleep_hours if health_record else 0}h, 
        Stress level: {health_record.stress_level if health_record else 5}/10.
        
        Provide helpful, personalized health advice. Keep responses concise and actionable."""
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": context},
                {"role": "user", "content": user_message}
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        ai_response = response.choices[0].message.content
        return jsonify({'success': True, 'response': ai_response})
        
    except Exception as e:
        return jsonify({
            'success': False, 
            'message': 'AI service temporarily unavailable. Please try again later.'
        })

@app.route('/api/reminders', methods=['GET', 'POST'])
@login_required
def manage_reminders():
    if request.method == 'POST':
        data = request.get_json()
        reminder = Reminder(
            user_id=current_user.id,
            title=data['title'],
            description=data.get('description', ''),
            reminder_type=data['type'],
            time=datetime.strptime(data['time'], '%H:%M').time()
        )
        db.session.add(reminder)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Reminder added successfully'})
    
    reminders = Reminder.query.filter_by(user_id=current_user.id, is_active=True).all()
    return jsonify({
        'reminders': [{
            'id': r.id,
            'title': r.title,
            'description': r.description,
            'type': r.reminder_type,
            'time': r.time.strftime('%H:%M')
        } for r in reminders]
    })

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)

@app.route('/api/profile', methods=['POST'])
@login_required
def update_profile():
    data = request.get_json()
    
    for field in ['age', 'weight', 'height', 'activity_level']:
        if field in data:
            setattr(current_user, field, data[field])
    
    db.session.commit()
    return jsonify({'success': True, 'message': 'Profile updated successfully'})

@app.route('/api/health-tips')
@login_required
def get_health_tips():
    category = request.args.get('category')
    tip = get_random_health_tip(category)
    return jsonify({'tip': tip})

@app.route('/api/health-score')
@login_required
def get_health_score():
    today = datetime.utcnow().date()
    health_record = HealthRecord.query.filter_by(user_id=current_user.id, date=today).first()
    
    if not health_record:
        return jsonify({'score': 0, 'message': 'No health data for today'})
    
    score = get_health_score(
        health_record.steps or 0,
        health_record.water_intake or 0,
        health_record.sleep_hours or 0,
        health_record.stress_level or 5
    )
    
    recommendations = get_health_recommendations(current_user, health_record)
    
    return jsonify({
        'score': score,
        'recommendations': recommendations,
        'bmi': calculate_bmi(current_user.weight, current_user.height) if current_user.weight and current_user.height else None
    })

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
