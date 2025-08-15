#!/bin/bash

# 🤖 Telegram Bot Deployment Script
# This script helps you deploy your bot to keep it running 24/7

set -e  # Exit on any error

echo "🚀 Starting Telegram Bot Deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if git is initialized
if [ ! -d ".git" ]; then
    print_status "Initializing git repository..."
    git init
    print_success "Git repository initialized"
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    print_warning ".env file not found. Creating from template..."
    if [ -f ".env.example" ]; then
        cp .env.example .env
        print_success ".env file created from template"
        print_warning "Please edit .env file with your actual values before deploying"
    else
        print_error ".env.example not found. Please create .env file manually"
        exit 1
    fi
fi

# Create necessary directories
print_status "Creating necessary directories..."
mkdir -p data logs uploads
print_success "Directories created"

# Check if all required files exist
print_status "Checking required files..."

required_files=("main.py" "requirements.txt" "Procfile" "runtime.txt")
for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        print_success "✓ $file exists"
    else
        print_error "✗ $file missing"
        exit 1
    fi
done

# Add files to git
print_status "Adding files to git..."
git add .
git status

# Check if there are changes to commit
if git diff --cached --quiet; then
    print_warning "No changes to commit"
else
    read -p "Do you want to commit these changes? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git commit -m "Deploy bot - $(date)"
        print_success "Changes committed"
    fi
fi

# Check if remote repository is configured
if ! git remote get-url origin > /dev/null 2>&1; then
    print_warning "No remote repository configured"
    echo "To deploy to cloud platforms, you need to:"
    echo "1. Create a GitHub repository"
    echo "2. Add it as remote: git remote add origin https://github.com/your-username/telegram-test-bot.git"
    echo "3. Push your code: git push -u origin main"
    echo ""
    echo "Then follow the deployment guide in deployment_guide.md"
else
    print_status "Remote repository found: $(git remote get-url origin)"
    read -p "Do you want to push to remote repository? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git push origin main
        print_success "Code pushed to remote repository"
    fi
fi

echo ""
print_success "Deployment preparation completed!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file with your actual bot token and admin IDs"
echo "2. Choose a deployment platform:"
echo "   - Railway (recommended): https://railway.app"
echo "   - Render: https://render.com"
echo "   - Heroku: https://heroku.com"
echo "3. Follow the deployment guide in deployment_guide.md"
echo ""
echo "🔧 Quick Railway deployment:"
echo "1. Go to https://railway.app"
echo "2. Sign up with GitHub"
echo "3. Click 'New Project' → 'Deploy from GitHub repo'"
echo "4. Select your repository"
echo "5. Add environment variables from your .env file"
echo "6. Deploy!"
echo ""
print_success "Your bot will be running 24/7! 🚀"
