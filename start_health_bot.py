#!/usr/bin/env python3
"""
Medical Health Assistant Bot Startup Script

This script helps you start both the Django backend and Streamlit frontend
for the Medical Health Assistant application.

Usage:
    python start_health_bot.py

Requirements:
    - Python 3.8+
    - All dependencies from requirements.txt installed
    - Django backend running on port 8000
    - Streamlit frontend running on port 8501
"""

import os
import sys
import subprocess
import time
import threading
from pathlib import Path

def check_dependencies():
    """Check if required packages are installed."""
    required_packages = [
        'streamlit', 'django', 'requests', 'scikit-learn', 
        'python-dotenv', 'numpy', 'pandas'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == 'python-dotenv':
                __import__('dotenv')
            elif package == 'scikit-learn':
                __import__('sklearn')
            else:
                __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing required packages: {', '.join(missing_packages)}")
        print("📦 Please install them using: pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed")
    return True

def start_django_backend():
    """Start the Django backend server."""
    print("🚀 Starting Django backend server...")
    os.chdir(Path(__file__).parent / "webbot")
    
    # Run Django migrations if needed
    try:
        subprocess.run([sys.executable, "manage.py", "migrate"], check=True, capture_output=True)
        print("✅ Database migrations completed")
    except subprocess.CalledProcessError as e:
        print(f"⚠️  Migration warning: {e}")
    
    # Start Django development server
    try:
        subprocess.run([sys.executable, "manage.py", "runserver", "127.0.0.1:8000"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Django server stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Django server error: {e}")

def start_streamlit_frontend():
    """Start the Streamlit frontend."""
    print("🚀 Starting Streamlit frontend...")
    os.chdir(Path(__file__).parent / "webbot")
    
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py", "--server.port", "8501"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Streamlit server stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Streamlit server error: {e}")

def main():
    """Main startup function."""
    print("🏥 Medical Health Assistant Bot")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    print("\n📋 Starting services...")
    print("• Django backend will run on: http://127.0.0.1:8000")
    print("• Streamlit frontend will run on: http://127.0.0.1:8501")
    print("• Press Ctrl+C to stop both services")
    print("\n" + "=" * 50)
    
    # Start Django backend in a separate thread
    django_thread = threading.Thread(target=start_django_backend, daemon=True)
    django_thread.start()
    
    # Wait a moment for Django to start
    time.sleep(3)
    
    # Start Streamlit frontend
    try:
        start_streamlit_frontend()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down Medical Health Assistant...")
        print("👋 Thank you for using the Medical Health Assistant!")

if __name__ == "__main__":
    main()
