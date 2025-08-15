# 🤖 Bot Deployment Guide - Keep Your Bot Alive 24/7

## 🎯 Overview
This guide shows you how to deploy your Telegram bot to various cloud platforms to keep it running 24/7 without needing your computer to be on.

## 🆓 Free Options (Recommended for Starters)

### 1. Railway (Recommended - Easiest)
**Cost:** Free tier available
**Pros:** Very easy setup, automatic deployments, good free tier
**Cons:** Limited free tier hours

#### Setup Steps:
1. **Create Railway Account**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub

2. **Prepare Your Bot**
   ```bash
   # Create a Procfile (tells Railway how to run your bot)
   echo "worker: python3 main.py" > Procfile
   ```

3. **Deploy**
   - Connect your GitHub repository
   - Railway will automatically detect Python
   - Add environment variables in Railway dashboard
   - Deploy!

4. **Environment Variables in Railway:**
   ```
   BOT_TOKEN=8064600512:AAETw8Oyn1BoQpTMj9JuHV8NGq9S7y1-5gY
   ADMIN_USER_IDS=412419408
   DATABASE_PATH=/app/data/bot.db
   LOG_LEVEL=INFO
   ```

### 2. Render (Great Free Option)
**Cost:** Free tier available
**Pros:** Good free tier, easy setup, reliable
**Cons:** Free tier has some limitations

#### Setup Steps:
1. **Create Render Account**
   - Go to [render.com](https://render.com)
   - Sign up with GitHub

2. **Create Web Service**
   - Connect your repository
   - Choose "Web Service"
   - Set build command: `pip install -r requirements.txt`
   - Set start command: `python3 main.py`

3. **Environment Variables:**
   - Add all variables from your `.env` file
   - Set `PORT=10000` (Render requirement)

### 3. Heroku (Classic Choice)
**Cost:** Free tier discontinued, paid plans start at $7/month
**Pros:** Very reliable, great documentation
**Cons:** No free tier anymore

#### Setup Steps:
1. **Install Heroku CLI**
   ```bash
   # macOS
   brew install heroku/brew/heroku
   ```

2. **Create Heroku App**
   ```bash
   heroku login
   heroku create your-bot-name
   ```

3. **Deploy**
   ```bash
   git add .
   git commit -m "Deploy bot"
   git push heroku main
   ```

4. **Set Environment Variables**
   ```bash
   heroku config:set BOT_TOKEN=8064600512:AAETw8Oyn1BoQpTMj9JuHV8NGq9S7y1-5gY
   heroku config:set ADMIN_USER_IDS=412419408
   ```

## 💰 Paid Options (For Production)

### 1. DigitalOcean Droplet ($5-10/month)
**Pros:** Full control, very reliable, scalable
**Cons:** Requires server management knowledge

#### Setup Steps:
1. **Create Droplet**
   - Ubuntu 22.04 LTS
   - Basic plan ($5/month)

2. **SSH into Server**
   ```bash
   ssh root@your-server-ip
   ```

3. **Install Dependencies**
   ```bash
   apt update
   apt install python3 python3-pip git nginx
   ```

4. **Deploy Bot**
   ```bash
   git clone https://github.com/your-username/telegram-test-bot.git
   cd telegram-test-bot
   pip3 install -r requirements.txt
   ```

5. **Create Systemd Service**
   ```bash
   sudo nano /etc/systemd/system/telegram-bot.service
   ```
   
   Add this content:
   ```ini
   [Unit]
   Description=Telegram Test Bot
   After=network.target

   [Service]
   Type=simple
   User=root
   WorkingDirectory=/root/telegram-test-bot
   ExecStart=/usr/bin/python3 main.py
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=multi-user.target
   ```

6. **Start Service**
   ```bash
   sudo systemctl enable telegram-bot
   sudo systemctl start telegram-bot
   sudo systemctl status telegram-bot
   ```

### 2. AWS EC2 ($3-15/month)
**Pros:** Very scalable, reliable, many services
**Cons:** More complex setup, can be expensive

### 3. Google Cloud Platform
**Pros:** Good free tier, reliable
**Cons:** Complex setup

## 🔧 Preparation Steps (Required for All Platforms)

### 1. Create a GitHub Repository
```bash
# Initialize git if not already done
git init
git add .
git commit -m "Initial commit"

# Create GitHub repository and push
git remote add origin https://github.com/your-username/telegram-test-bot.git
git push -u origin main
```

### 2. Create Required Files

#### Procfile (for Railway/Heroku)
```bash
echo "worker: python3 main.py" > Procfile
```

#### runtime.txt (specify Python version)
```bash
echo "python-3.11.0" > runtime.txt
```

#### requirements.txt (already exists)
Make sure all dependencies are listed.

### 3. Update main.py for Cloud Deployment
Add this to the top of your `main.py`:

```python
import os
import sys

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Ensure data directory exists
os.makedirs('data', exist_ok=True)
os.makedirs('logs', exist_ok=True)
```

## 🌐 Environment Variables Setup

### Required Variables for All Platforms:
```bash
BOT_TOKEN=8064600512:AAETw8Oyn1BoQpTMj9JuHV8NGq9S7y1-5gY
ADMIN_USER_IDS=412419408
DATABASE_PATH=data/bot.db
LOG_LEVEL=INFO
LOG_FILE=logs/bot.log
MAX_FILE_SIZE=10485760
ALLOWED_FILE_TYPES=pdf,doc,docx,txt,png,jpg,jpeg,zip,rar
BOT_NAME=Test Task Bot
WELCOME_MESSAGE=Welcome to our test task collection bot!
TASK_CATEGORIES=Frontend Development,Backend Development,Full Stack Development
DIFFICULTY_LEVELS=Junior,Middle,Senior
```

## 📊 Monitoring & Maintenance

### 1. Log Monitoring
```bash
# View logs (if using systemd)
sudo journalctl -u telegram-bot -f

# View log files
tail -f logs/bot.log
```

### 2. Health Checks
Add this endpoint to your bot for monitoring:

```python
# Add to main.py
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'bot_running': True,
        'timestamp': datetime.now().isoformat()
    })

# Run Flask in a separate thread
import threading
def run_flask():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))

threading.Thread(target=run_flask, daemon=True).start()
```

### 3. Automatic Restarts
Most cloud platforms handle this automatically, but for VPS:

```bash
# Check if bot is running
sudo systemctl is-active telegram-bot

# Restart if needed
sudo systemctl restart telegram-bot
```

## 🚀 Quick Start - Railway (Recommended)

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Ready for deployment"
   git push origin main
   ```

2. **Deploy on Railway**
   - Go to [railway.app](https://railway.app)
   - Click "New Project"
   - Choose "Deploy from GitHub repo"
   - Select your repository
   - Add environment variables
   - Deploy!

3. **Test Your Bot**
   - Send `/start` to your bot
   - Check if it responds
   - Test admin commands

## 💡 Pro Tips

### 1. Database Backup
```bash
# Backup SQLite database
cp data/bot.db data/bot_backup_$(date +%Y%m%d).db
```

### 2. Error Handling
Add this to your bot for better error handling:

```python
import traceback
from telegram.error import NetworkError, Unauthorized

async def error_handler(update, context):
    logger.error(f"Exception while handling an update: {context.error}")
    logger.error(traceback.format_exc())
    
    # Notify admin of errors
    if update and update.effective_chat:
        await context.bot.send_message(
            chat_id=ADMIN_USER_IDS[0],
            text=f"Bot error: {context.error}"
        )

# Add to your application
application.add_error_handler(error_handler)
```

### 3. Performance Monitoring
```python
import time

async def log_performance(func):
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()
        logger.info(f"{func.__name__} took {end_time - start_time:.2f} seconds")
        return result
    return wrapper
```

## 🔒 Security Considerations

1. **Never commit sensitive data**
   - Keep `.env` file in `.gitignore`
   - Use environment variables in cloud platforms

2. **Regular updates**
   - Keep dependencies updated
   - Monitor for security patches

3. **Access control**
   - Limit admin access to trusted users
   - Use strong bot tokens

## 📞 Support

If you encounter issues:

1. **Check logs** for error messages
2. **Verify environment variables** are set correctly
3. **Test locally** before deploying
4. **Check platform status** pages for outages

## 🎯 Recommended Path

1. **Start with Railway** (free, easy)
2. **Test thoroughly** with your bot
3. **Scale up** to paid options if needed
4. **Monitor performance** and adjust

Your bot will be running 24/7 and collecting test tasks from candidates automatically! 🚀
