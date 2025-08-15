# 🔧 Manual User ID Setup

Since you need to install developer tools first, here's how to get your Telegram user IDs manually:

## Method 1: Use @userinfobot (Recommended)

1. **Go to Telegram** and search for `@userinfobot`
2. **Start a chat** with this bot
3. **Send any message** to it (like "hello")
4. **Copy your User ID** from the response
5. **Repeat for @ainekl** - have them do the same steps

## Method 2: Use @RawDataBot

1. **Go to Telegram** and search for `@RawDataBot`
2. **Start a chat** with this bot
3. **Send any message** to it
4. **Look for "id"** in the response and copy that number
5. **Repeat for @ainekl**

## Method 3: Use Telegram Web

1. **Go to** https://web.telegram.org
2. **Open browser developer tools** (F12)
3. **Go to Console tab**
4. **Type**: `window.Telegram.WebView.initDataUnsafe.user.id`
5. **Press Enter** - this will show your user ID
6. **Repeat for @ainekl**

## Method 4: Install Developer Tools First

If you want to use the helper script:

```bash
# Install Xcode Command Line Tools
xcode-select --install

# Wait for installation to complete, then:
python3 get_user_ids.py
```

## After Getting User IDs

Once you have the numeric IDs (they look like `123456789`), update your `.env` file:

```bash
nano .env
```

Change this line:
```
ADMIN_USER_IDS=123456789,987654321
```

Replace with your actual numeric IDs (comma-separated, no spaces).

## Example

If your ID is `123456789` and @ainekl's ID is `987654321`, your line should look like:
```
ADMIN_USER_IDS=123456789,987654321
```

## Next Steps

After updating the .env file:
1. Install dependencies: `pip3 install -r requirements.txt`
2. Run the bot: `python3 main.py`
3. Test with `/start` and `/admin`

## Quick Test

Once configured, you can test if the admin IDs are correct by:
1. Running the bot
2. Sending `/admin` to your bot
3. If you see the admin panel, the IDs are correct
4. If you get "Access denied", the IDs are wrong
