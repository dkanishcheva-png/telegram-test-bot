#!/usr/bin/env python3
"""
Simple Telegram Bot Test
This is a minimal version to test if your bot token works.
"""

import json
import urllib.request
import urllib.parse
import time

# Your bot configuration
BOT_TOKEN = "8064600512:AAETw8Oyn1BoQpTMj9JuHV8NGq9S7y1-5gY"
ADMIN_USER_ID = 412419408

def send_message(chat_id, text):
    """Send a message to a chat."""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {
        'chat_id': chat_id,
        'text': text,
        'parse_mode': 'HTML'
    }
    
    data = urllib.parse.urlencode(data).encode('utf-8')
    req = urllib.request.Request(url, data=data)
    
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        print(f"Error sending message: {e}")
        return None

def get_updates(offset=None):
    """Get updates from Telegram."""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    if offset:
        url += f"?offset={offset}"
    
    try:
        with urllib.request.urlopen(url) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        print(f"Error getting updates: {e}")
        return None

def handle_command(message):
    """Handle incoming commands."""
    chat_id = message['chat']['id']
    user_id = message['from']['id']
    text = message.get('text', '')
    
    if text == '/start':
        response = """
🤖 <b>Welcome to Test Task Collection Bot!</b>

I'm here to help you submit test tasks.

<b>Available commands:</b>
• /start - Show this menu
• /help - Show help
• /admin - Admin panel (admin only)
• /status - Check submission status

Use /help for more information.
        """.strip()
        
        send_message(chat_id, response)
        
    elif text == '/help':
        response = """
📚 <b>Bot Help</b>

<b>For Candidates:</b>
• /start - Begin test task submission
• /help - Show this help message
• /status - Check your submission status

<b>For Admins:</b>
• /admin - Access admin panel

<b>Note:</b> Test task submission feature is coming soon!
        """.strip()
        
        send_message(chat_id, response)
        
    elif text == '/admin':
        if user_id == ADMIN_USER_ID:
            response = """
👨‍💼 <b>Admin Panel</b>

Welcome, Admin!

<b>Quick Stats:</b>
• Pending Submissions: 0
• Active Sessions: 0

<b>Available Actions:</b>
• Review submissions (coming soon)
• View statistics (coming soon)
• Manage candidates (coming soon)

This is a test version. Full admin features will be available soon!
            """.strip()
        else:
            response = "❌ <b>Access denied.</b> Admin privileges required."
        
        send_message(chat_id, response)
        
    elif text == '/status':
        response = """
📋 <b>Submission Status</b>

You haven't submitted any test tasks yet.

Use /start to begin your first submission when the feature is available.
        """.strip()
        
        send_message(chat_id, response)
        
    else:
        # Echo back any other message
        response = f"🤖 You said: {text}\n\nUse /help to see available commands."
        send_message(chat_id, response)

def main():
    """Main bot loop."""
    print("🤖 Starting Simple Test Bot...")
    print(f"📱 Bot Token: {BOT_TOKEN[:20]}...")
    print(f"👤 Admin ID: {ADMIN_USER_ID}")
    print("⏹️  Press Ctrl+C to stop")
    
    offset = None
    
    while True:
        try:
            # Get updates
            updates = get_updates(offset)
            
            if updates and updates.get('ok'):
                for update in updates['result']:
                    offset = update['update_id'] + 1
                    
                    if 'message' in update:
                        message = update['message']
                        print(f"📨 Message from {message['from'].get('username', 'Unknown')}: {message.get('text', 'No text')}")
                        handle_command(message)
            
            # Wait before next check
            time.sleep(1)
            
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped by user")
            break
        except Exception as e:
            print(f"❌ Error in main loop: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
