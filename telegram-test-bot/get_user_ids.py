#!/usr/bin/env python3
"""
Script to get Telegram user IDs for admin configuration.
Run this script and send a message to your bot to get your user ID.
"""

import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, filters

# Your bot token
BOT_TOKEN = "8064600512:AAETw8Oyn1BoQpTMj9JuHV8NGq9S7y1-5gY"

async def handle_message(update: Update, context):
    """Handle incoming messages and show user ID."""
    user = update.effective_user
    message = f"""
👤 User Information:

🆔 User ID: {user.id}
👤 Username: @{user.username or 'No username'}
📝 First Name: {user.first_name}
📝 Last Name: {user.last_name or 'No last name'}

💡 Copy the User ID number above and add it to your .env file in the ADMIN_USER_IDS section.
    """.strip()
    
    await update.message.reply_text(message)
    print(f"User {user.username or user.first_name} (ID: {user.id}) sent a message")

async def main():
    """Main function."""
    print("🤖 Starting user ID helper bot...")
    print("📱 Send any message to your bot to get your user ID")
    print("⏹️  Press Ctrl+C to stop the bot")
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add message handler
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Start the bot
    await application.initialize()
    await application.start()
    await application.updater.start_polling()
    
    try:
        # Keep the bot running
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        print("\n🛑 Stopping bot...")
    finally:
        await application.updater.stop()
        await application.stop()
        await application.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
