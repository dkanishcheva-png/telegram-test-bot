# 🚀 Quick Setup Guide

## Step 1: Get Your Telegram User IDs

Since you provided usernames (`@kanishchevad` and `@ainekl`), we need to get your actual numeric Telegram user IDs.

1. **Run the helper script**:
   ```bash
   python get_user_ids.py
   ```

2. **Send a message to your bot** on Telegram (any message will work)

3. **Copy the User ID numbers** that the bot replies with

4. **Stop the helper script** with Ctrl+C

## Step 2: Configure Admin User IDs

1. **Edit the .env file**:
   ```bash
   nano .env
   ```

2. **Update the ADMIN_USER_IDS line** with your numeric IDs:
   ```
   ADMIN_USER_IDS=123456789,987654321
   ```
   (Replace with the actual numbers you got from step 1)

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 4: Run the Bot

```bash
python main.py
```

## Step 5: Test the Bot

1. **Send `/start`** to your bot on Telegram
2. **Try the admin panel** by sending `/admin`
3. **Test submission flow** by selecting "Submit Test Task"

## 🔧 Your Current Configuration

- **Bot Token**: ✅ Configured
- **Admin User IDs**: ⏳ Need to get numeric IDs
- **Database**: Will be created automatically
- **File Storage**: Will be created automatically

## 📋 What's Ready

✅ Bot token configured  
✅ Database structure ready  
✅ File upload system ready  
✅ Admin panel ready  
✅ Submission flow ready  
✅ Notification system ready  

## 🎯 Next Steps After Setup

1. **Test the bot** with `/start`
2. **Customize task categories** in .env if needed
3. **Share the bot** with candidates
4. **Monitor submissions** through admin panel

## 🆘 Troubleshooting

If you get errors:
1. Make sure all dependencies are installed
2. Check that your bot token is correct
3. Verify admin user IDs are numeric (not usernames)
4. Check the logs in the `logs/` directory

## 📞 Support

The bot includes comprehensive logging. Check `logs/bot.log` for detailed information about any issues.
