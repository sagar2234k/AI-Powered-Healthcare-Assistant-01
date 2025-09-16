#!/usr/bin/env python3
"""
Setup script for AI Healthcare Assistant
This script sets up the environment and runs the application
"""
import os
import sys
import subprocess

def install_requirements():
    """Install required packages"""
    print("📦 Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install requirements. Please install manually:")
        print("pip3 install -r requirements.txt")
        return False

def create_env_file():
    """Create .env file from template"""
    if not os.path.exists('.env'):
        print("📝 Creating .env file from template...")
        with open('.env.example', 'r') as template:
            content = template.read()
        
        # Replace with default values for local development
        content = content.replace('your-secret-key-here', 'dev-secret-key-12345')
        content = content.replace('your-openai-api-key-here', 'sk-your-openai-key-here')
        
        with open('.env', 'w') as env_file:
            env_file.write(content)
        
        print("✅ .env file created! Please update with your actual API keys.")
    else:
        print("✅ .env file already exists")

def run_tests():
    """Run application tests"""
    print("🧪 Running tests...")
    try:
        subprocess.check_call([sys.executable, "test_app.py"])
        print("✅ All tests passed!")
        return True
    except subprocess.CalledProcessError:
        print("⚠️ Some tests failed, but the app should still work")
        return False

def start_app():
    """Start the Flask application"""
    print("🚀 Starting AI Healthcare Assistant...")
    print("📱 Open http://localhost:5000 in your browser")
    print("🛑 Press Ctrl+C to stop the server")
    
    try:
        subprocess.check_call([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n👋 Application stopped. Thanks for using AI Healthcare Assistant!")

def main():
    """Main setup function"""
    print("🏥 AI Healthcare Assistant Setup")
    print("=" * 40)
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Setup steps
    create_env_file()
    
    if install_requirements():
        run_tests()
        
        print("\n🎉 Setup complete!")
        print("\n📋 Quick start:")
        print("1. Update .env file with your OpenAI API key (optional)")
        print("2. Run: python3 app.py")
        print("3. Open: http://localhost:5000")
        
        # Ask if user wants to start the app now
        response = input("\n🚀 Start the application now? (y/n): ").lower()
        if response in ['y', 'yes']:
            start_app()
    else:
        print("\n❌ Setup failed. Please install requirements manually.")

if __name__ == "__main__":
    main()
