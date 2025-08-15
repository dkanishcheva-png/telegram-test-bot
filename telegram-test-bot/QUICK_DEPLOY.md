# 🚀 Quick Manual Deployment Guide

Since we can't run the automated script due to system setup, here's how to deploy your bot manually:

## ✅ Your Bot is Ready!

All required files are already created:
- ✅ `main.py` - Main bot application
- ✅ `requirements.txt` - Python dependencies
- ✅ `Procfile` - Cloud deployment configuration
- ✅ `runtime.txt` - Python version specification
- ✅ `.gitignore` - Protects sensitive files
- ✅ `.env` - Your bot configuration

## 🎯 Recommended: Railway (Easiest & Free)

### Step 1: Create GitHub Repository
1. Go to [GitHub.com](https://github.com)
2. Click "New repository"
3. Name it: `telegram-test-bot`
4. Make it **Public** (for free deployment)
5. Don't initialize with README (we already have one)

### Step 2: Upload Your Code
Since we can't use git commands, you can:

**Option A: GitHub Web Interface**
1. Go to your new repository
2. Click "uploading an existing file"
3. Drag and drop all files from your `telegram-test-bot` folder
4. Commit the changes

**Option B: GitHub Desktop**
1. Download [GitHub Desktop](https://desktop.github.com/)
2. Clone your repository
3. Copy all files from `telegram-test-bot` to the cloned folder
4. Commit and push

### Step 3: Deploy on Railway
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project"
4. Choose "Deploy from GitHub repo"
5. Select your `telegram-test-bot` repository
6. Railway will automatically detect it's a Python project

### Step 4: Configure Environment Variables
In Railway dashboard, go to "Variables" tab and add:

```
BOT_TOKEN=8064600512:AAETw8Oyn1BoQpTMj9JuHV8NGq9S7y1-5gY
ADMIN_USER_IDS=412419408
DATABASE_PATH=/app/data/bot.db
LOG_LEVEL=INFO
LOG_FILE=/app/logs/bot.log
MAX_FILE_SIZE=10485760
ALLOWED_FILE_TYPES=pdf,doc,docx,txt,png,jpg,jpeg,zip,rar
BOT_NAME=Test Task Bot
WELCOME_MESSAGE=Welcome to our test task collection bot!
TASK_CATEGORIES=Frontend Development,Backend Development,Full Stack Development
DIFFICULTY_LEVELS=Junior,Middle,Senior
```

### Step 5: Deploy!
1. Click "Deploy Now"
2. Wait for deployment to complete (2-3 minutes)
3. Your bot will be running 24/7! 🎉

## 🔧 Alternative: Render (Also Free)

1. Go to [render.com](https://render.com)
2. Sign up with GitHub
3. Click "New Web Service"
4. Connect your repository
5. Set build command: `pip install -r requirements.txt`
6. Set start command: `python3 main.py`
7. Add the same environment variables as above
8. Deploy!

## 🧪 Test Your Deployed Bot

Once deployed:
1. Send `/start` to your bot (@YangoSupportTest_bot)
2. Test the `/admin` command
3. Check if it responds correctly

## 📊 Monitor Your Bot

### Railway:
- Go to your project dashboard
- Check "Deployments" tab for logs
- Monitor "Metrics" for performance

### Render:
- Go to your service dashboard
- Check "Logs" tab for real-time logs
- Monitor "Metrics" for usage

## 🔄 Update Your Bot

To update your bot:
1. Make changes to your local files
2. Upload to GitHub (same way as initial upload)
3. Railway/Render will automatically redeploy

## 🆘 Troubleshooting

### Bot Not Responding:
1. Check deployment logs for errors
2. Verify environment variables are set correctly
3. Make sure bot token is valid

### Database Issues:
1. Check if `data` directory exists
2. Verify database path is correct
3. Check file permissions

### Common Errors:
- **Module not found**: Check `requirements.txt`
- **Permission denied**: Check file paths
- **Token invalid**: Verify bot token

## 🎯 Success Checklist

- [ ] GitHub repository created
- [ ] Code uploaded to GitHub
- [ ] Railway/Render project created
- [ ] Environment variables configured
- [ ] Bot deployed successfully
- [ ] Bot responds to `/start`
- [ ] Admin commands work
- [ ] Bot runs 24/7

## 💡 Pro Tips

1. **Start with Railway** - It's the easiest option
2. **Use free tiers** - Perfect for testing
3. **Monitor logs** - Check for errors regularly
4. **Backup data** - Export database periodically
5. **Test thoroughly** - Before sharing with candidates

## 🚀 Your Bot Will Be Running 24/7!

Once deployed, your bot will:
- ✅ Respond to candidates 24/7
- ✅ Collect test task submissions
- ✅ Store data in cloud database
- ✅ Send notifications to admins
- ✅ Auto-restart if it crashes

No more keeping your computer on! 🌟

---

**Need help?** Check the full `deployment_guide.md` for detailed instructions on other platforms.
