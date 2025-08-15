#!/usr/bin/env python3
"""
Telegram Test Task Collection Bot

Main application entry point for the Telegram bot that collects test tasks from candidates.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters
from loguru import logger

from config.settings import settings
from src.services.database import DatabaseService
from src.services.file_service import FileService
from src.services.notification_service import NotificationService
from src.utils.conversation_state import StateManager
from src.handlers.command_handlers import CommandHandlers
from src.handlers.message_handlers import MessageHandlers
from src.handlers.admin_handlers import AdminHandlers

class TestTaskBot:
    """Main bot application class."""
    
    def __init__(self):
        """Initialize the bot application."""
        self.application = None
        self.db_service = None
        self.file_service = None
        self.notification_service = None
        self.state_manager = None
        self.command_handlers = None
        self.message_handlers = None
        self.admin_handlers = None
    
    async def initialize(self):
        """Initialize all services and handlers."""
        logger.info("Initializing Test Task Collection Bot...")
        
        # Validate settings
        try:
            settings.validate()
            logger.info("Settings validated successfully")
        except ValueError as e:
            logger.error(f"Settings validation failed: {e}")
            sys.exit(1)
        
        # Initialize services
        self.db_service = DatabaseService()
        self.file_service = FileService()
        self.state_manager = StateManager()
        
        # Initialize application
        self.application = Application.builder().token(settings.BOT_TOKEN).build()
        
        # Initialize notification service after application
        self.notification_service = NotificationService(self.application.bot)
        
        # Initialize handlers
        self.command_handlers = CommandHandlers(
            self.db_service, 
            self.notification_service, 
            self.state_manager
        )
        self.message_handlers = MessageHandlers(
            self.db_service,
            self.file_service,
            self.notification_service,
            self.state_manager
        )
        self.admin_handlers = AdminHandlers(
            self.db_service,
            self.notification_service,
            self.state_manager
        )
        
        # Setup handlers
        self._setup_handlers()
        
        logger.info("Bot initialization completed")
    
    def _setup_handlers(self):
        """Setup all bot handlers."""
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.command_handlers.start_command))
        self.application.add_handler(CommandHandler("help", self.command_handlers.help_command))
        self.application.add_handler(CommandHandler("status", self.command_handlers.status_command))
        self.application.add_handler(CommandHandler("cancel", self.command_handlers.cancel_command))
        self.application.add_handler(CommandHandler("admin", self.command_handlers.admin_command))
        
        # Callback query handler
        self.application.add_handler(CallbackQueryHandler(self._handle_callback_query))
        
        # Message handlers
        self.application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND, 
            self.message_handlers.handle_text_message
        ))
        
        # File handlers
        self.application.add_handler(MessageHandler(
            filters.Document.ALL, 
            self.message_handlers.handle_document
        ))
        
        # Photo handlers
        self.application.add_handler(MessageHandler(
            filters.PHOTO, 
            self.message_handlers.handle_photo
        ))
        
        # Error handler
        self.application.add_error_handler(self._error_handler)
        
        logger.info("Handlers setup completed")
    
    async def _handle_callback_query(self, update: Update, context):
        """Route callback queries to appropriate handlers."""
        query = update.callback_query
        data = query.data
        
        # Route to command handlers for main menu callbacks
        if data in ["submit_task", "check_status", "help", "admin_panel", 
                   "review_submissions", "view_stats", "manage_candidates", 
                   "manage_tasks", "export_data", "back_to_menu"]:
            await self.command_handlers.handle_callback_query(update, context)
        
        # Route to admin handlers for admin-specific callbacks
        elif data.startswith(("approve_", "reject_", "revision_", "score_")):
            await self.admin_handlers.handle_callback_query(update, context)
        
        # Route to message handlers for other callbacks
        else:
            await self.message_handlers.handle_callback_query(update, context)
    
    async def _error_handler(self, update: Update, context):
        """Handle errors in the bot."""
        logger.error(f"Exception while handling an update: {context.error}")
        
        # Send error message to user if possible
        if update and update.effective_user:
            try:
                await self.notification_service.send_error_message(
                    update.effective_user.id,
                    "An error occurred while processing your request. Please try again."
                )
            except Exception as e:
                logger.error(f"Failed to send error message: {e}")
    
    async def start(self):
        """Start the bot."""
        logger.info("Starting Test Task Collection Bot...")
        
        # Start the application
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        
        logger.info("Bot started successfully!")
        logger.info(f"Bot name: {settings.BOT_NAME}")
        logger.info(f"Admin users: {settings.ADMIN_USER_IDS}")
        
        # Keep the bot running
        try:
            await asyncio.Event().wait()
        except KeyboardInterrupt:
            logger.info("Received shutdown signal")
        finally:
            await self.stop()
    
    async def stop(self):
        """Stop the bot."""
        logger.info("Stopping Test Task Collection Bot...")
        
        if self.application:
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
        
        logger.info("Bot stopped successfully")

async def main():
    """Main entry point."""
    # Setup logging
    logger.remove()
    logger.add(
        sys.stdout,
        level=settings.LOG_LEVEL,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
    )
    logger.add(
        settings.LOG_FILE,
        level=settings.LOG_LEVEL,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation="1 day",
        retention="30 days"
    )
    
    # Create and run bot
    bot = TestTaskBot()
    await bot.initialize()
    await bot.start()

if __name__ == "__main__":
    # Run the bot
    asyncio.run(main())
