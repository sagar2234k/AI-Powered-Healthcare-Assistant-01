"""
Test script for the AI Healthcare Assistant
Run this to verify the application works correctly
"""
import unittest
import tempfile
import os
from app import app, db, User, HealthRecord
from utils.health_calculator import calculate_bmi, get_health_score

class HealthcareAppTestCase(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures"""
        self.db_fd, app.config['DATABASE'] = tempfile.mkstemp()
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app = app.test_client()
        
        with app.app_context():
            db.create_all()
    
    def tearDown(self):
        """Clean up after tests"""
        os.close(self.db_fd)
        os.unlink(app.config['DATABASE'])
    
    def test_index_page(self):
        """Test the main landing page"""
        rv = self.app.get('/')
        assert b'AI-Powered Healthcare Assistant' in rv.data
    
    def test_user_registration(self):
        """Test user registration"""
        rv = self.app.post('/register', 
                          json={
                              'username': 'testuser',
                              'email': 'test@example.com',
                              'password': 'testpass123'
                          })
        data = rv.get_json()
        assert data['success'] == True
    
    def test_bmi_calculation(self):
        """Test BMI calculation utility"""
        bmi = calculate_bmi(70, 175)  # 70kg, 175cm
        assert bmi == 22.9
    
    def test_health_score(self):
        """Test health score calculation"""
        score = get_health_score(10000, 2.5, 8, 3)
        assert score > 80  # Should be a good score
    
    def test_login_logout(self):
        """Test user login and logout"""
        # First register a user
        self.app.post('/register', 
                     json={
                         'username': 'testuser',
                         'email': 'test@example.com',
                         'password': 'testpass123'
                     })
        
        # Then try to login
        rv = self.app.post('/login',
                          json={
                              'username': 'testuser',
                              'password': 'testpass123'
                          })
        data = rv.get_json()
        assert data['success'] == True

if __name__ == '__main__':
    print("Running AI Healthcare Assistant Tests...")
    unittest.main(verbosity=2)
