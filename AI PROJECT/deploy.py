"""
Deployment script for AI Healthcare Assistant
This script helps prepare the application for various deployment platforms
"""
import os
import shutil
import json
from pathlib import Path

def create_static_build():
    """Create a static build for GitHub Pages deployment"""
    print("Creating static build for GitHub Pages...")
    
    # Create build directory
    build_dir = Path("build")
    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir()
    
    # Copy static files
    shutil.copytree("static", build_dir / "static")
    
    # Create a simple index.html for GitHub Pages
    index_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Healthcare Assistant</title>
    <link rel="stylesheet" href="static/css/style.css">
    <style>
        .demo-notice {
            background: linear-gradient(135deg, #4f46e5, #06b6d4);
            color: white;
            padding: 1rem;
            text-align: center;
            margin-bottom: 2rem;
        }
    </style>
</head>
<body>
    <div class="demo-notice">
        <h3>🚀 AI Healthcare Assistant - Demo Version</h3>
        <p>This is a static demo. For full functionality, deploy the Flask application to Heroku or similar platform.</p>
    </div>
    
    <div class="hero">
        <div class="container">
            <h1>🤖 AI-Powered Healthcare Assistant</h1>
            <p>Your personal health companion for busy students and professionals</p>
            <div class="flex justify-center gap-2">
                <a href="https://github.com/yourusername/ai-healthcare-assistant" class="btn btn-primary">View on GitHub</a>
                <a href="#features" class="btn btn-outline">Learn More</a>
            </div>
        </div>
    </div>

    <div class="container" id="features">
        <div class="features-grid">
            <div class="feature-card">
                <div class="feature-icon">📊</div>
                <h3>Health Monitoring</h3>
                <p>Track your daily activities, diet, sleep, and wellness metrics in one place.</p>
            </div>
            
            <div class="feature-card">
                <div class="feature-icon">🤖</div>
                <h3>AI Health Assistant</h3>
                <p>Get personalized health advice and tips powered by advanced AI technology.</p>
            </div>
            
            <div class="feature-card">
                <div class="feature-icon">⏰</div>
                <h3>Smart Reminders</h3>
                <p>Never miss your water intake, medications, or health checkups with intelligent notifications.</p>
            </div>
            
            <div class="feature-card">
                <div class="feature-icon">📈</div>
                <h3>Health Analytics</h3>
                <p>Visualize your health trends and get insights to improve your wellness journey.</p>
            </div>
        </div>

        <div class="card text-center">
            <h2>🛠️ Tech Stack</h2>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin: 2rem 0;">
                <div><strong>Backend:</strong> Python Flask</div>
                <div><strong>Frontend:</strong> HTML5, CSS3, JavaScript</div>
                <div><strong>Database:</strong> SQLite/PostgreSQL</div>
                <div><strong>AI:</strong> OpenAI GPT API</div>
                <div><strong>Charts:</strong> Chart.js</div>
                <div><strong>Deployment:</strong> Heroku/GitHub Pages</div>
            </div>
        </div>

        <div class="card text-center">
            <h2>🚀 Quick Start</h2>
            <ol style="text-align: left; max-width: 600px; margin: 0 auto;">
                <li>Clone the repository</li>
                <li>Install dependencies: <code>pip install -r requirements.txt</code></li>
                <li>Set up environment variables (see .env.example)</li>
                <li>Run: <code>python app.py</code></li>
                <li>Open <code>http://localhost:5000</code></li>
            </ol>
        </div>
    </div>

    <script src="static/js/main.js"></script>
</body>
</html>"""
    
    with open(build_dir / "index.html", "w") as f:
        f.write(index_content)
    
    print(f"✅ Static build created in {build_dir}")
    return build_dir

def create_heroku_config():
    """Create Heroku deployment configuration"""
    print("Creating Heroku configuration...")
    
    # Procfile already exists
    
    # Create app.json for Heroku
    app_json = {
        "name": "AI Healthcare Assistant",
        "description": "AI-powered healthcare assistant for busy students and professionals",
        "repository": "https://github.com/yourusername/ai-healthcare-assistant",
        "logo": "https://cdn.jsdelivr.net/gh/yourusername/ai-healthcare-assistant/static/images/logo.png",
        "keywords": ["python", "flask", "healthcare", "ai", "wellness"],
        "env": {
            "SECRET_KEY": {
                "description": "A secret key for verifying the integrity of signed cookies.",
                "generator": "secret"
            },
            "OPENAI_API_KEY": {
                "description": "OpenAI API key for AI chat functionality (optional)",
                "required": False
            }
        },
        "formation": {
            "web": {
                "quantity": 1,
                "size": "free"
            }
        },
        "addons": [
            "heroku-postgresql:hobby-dev"
        ],
        "buildpacks": [
            {
                "url": "heroku/python"
            }
        ]
    }
    
    with open("app.json", "w") as f:
        json.dump(app_json, f, indent=2)
    
    print("✅ Heroku configuration created")

def create_docker_config():
    """Create Docker configuration"""
    print("Creating Docker configuration...")
    
    dockerfile_content = """FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
"""
    
    with open("Dockerfile", "w") as f:
        f.write(dockerfile_content)
    
    docker_compose_content = """version: '3.8'
services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - SECRET_KEY=your-secret-key-here
      - DATABASE_URL=sqlite:///healthcare_assistant.db
    volumes:
      - .:/app
"""
    
    with open("docker-compose.yml", "w") as f:
        f.write(docker_compose_content)
    
    print("✅ Docker configuration created")

def main():
    """Main deployment preparation function"""
    print("🚀 Preparing AI Healthcare Assistant for deployment...\n")
    
    # Create different deployment configurations
    create_static_build()
    create_heroku_config()
    create_docker_config()
    
    print("\n✅ Deployment preparation complete!")
    print("\n📋 Next steps:")
    print("1. For GitHub Pages: Push the 'build' folder contents to gh-pages branch")
    print("2. For Heroku: git push heroku main")
    print("3. For Docker: docker-compose up")
    print("4. Don't forget to set environment variables!")

if __name__ == "__main__":
    main()
