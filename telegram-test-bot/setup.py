#!/usr/bin/env python3
"""
Setup script for Telegram Test Task Collection Bot

This script helps you configure and run the bot for the first time.
"""

import os
import sys
import shutil
from pathlib import Path

def create_env_file():
    """Create .env file from template."""
    env_template = "env.example"
    env_file = ".env"
    
    if os.path.exists(env_file):
        print(f"⚠️  {env_file} already exists. Skipping creation.")
        return
    
    if not os.path.exists(env_template):
        print(f"❌ {env_template} not found. Please create it first.")
        return
    
    shutil.copy(env_template, env_file)
    print(f"✅ Created {env_file} from template.")
    print("📝 Please edit the .env file with your bot token and other settings.")

def create_directories():
    """Create necessary directories."""
    directories = [
        "data",
        "data/uploads", 
        "logs",
        "tests"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import telegram
        import dotenv
        import pydantic
        import loguru
        import aiofiles
        print("✅ All required dependencies are installed.")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("📦 Please install dependencies with: pip install -r requirements.txt")
        return False

def validate_env_file():
    """Validate that .env file has required settings."""
    env_file = ".env"
    
    if not os.path.exists(env_file):
        print(f"❌ {env_file} not found. Please run setup first.")
        return False
    
    required_vars = ["BOT_TOKEN", "ADMIN_USER_IDS"]
    missing_vars = []
    
    with open(env_file, 'r') as f:
        content = f.read()
        for var in required_vars:
            if f"{var}=" not in content or f"{var}=" in content and "your_" in content:
                missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing or not configured variables in {env_file}:")
        for var in missing_vars:
            print(f"   - {var}")
        return False
    
    print("✅ Environment file is properly configured.")
    return True

def main():
    """Main setup function."""
    print("🤖 Telegram Test Task Collection Bot Setup")
    print("=" * 50)
    
    # Check dependencies
    print("\n📦 Checking dependencies...")
    if not check_dependencies():
        return
    
    # Create directories
    print("\n📁 Creating directories...")
    create_directories()
    
    # Create .env file
    print("\n⚙️  Setting up environment...")
    create_env_file()
    
    # Validate configuration
    print("\n🔍 Validating configuration...")
    if validate_env_file():
        print("\n🎉 Setup completed successfully!")
        print("\n📋 Next steps:")
        print("1. Edit the .env file with your bot token and admin user IDs")
        print("2. Run the bot with: python main.py")
        print("3. Test the bot by sending /start to it on Telegram")
    else:
        print("\n❌ Setup incomplete. Please configure the .env file and run setup again.")

if __name__ == "__main__":
    main()
