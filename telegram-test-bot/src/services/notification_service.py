from typing import List, Optional
from datetime import datetime
from loguru import logger

from config.settings import settings
from src.models.submission import SubmissionStatus

class NotificationService:
    """Service for handling notifications."""
    
    def __init__(self, bot):
        self.bot = bot
    
    async def send_welcome_message(self, user_id: int, first_name: str) -> bool:
        """Send welcome message to new user."""
        try:
            message = f"""
🎉 Welcome, {first_name}!

I'm your Test Task Collection Bot. I'm here to help you submit your test assignments.

Here's what you can do:
• Use /start to begin submitting a test task
• Use /help to see available commands
• Use /status to check your submission status

Let's get started! Use /start to begin your test task submission.
            """.strip()
            
            await self.bot.send_message(chat_id=user_id, text=message)
            logger.info(f"Welcome message sent to user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error sending welcome message: {e}")
            return False
    
    async def send_submission_confirmation(self, user_id: int, submission_id: int) -> bool:
        """Send confirmation message when submission is created."""
        try:
            message = f"""
✅ Your test task submission has been received!

📋 Submission ID: #{submission_id}
📊 Status: Pending Review
⏰ Submitted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

We'll review your submission and get back to you soon. You'll receive a notification when the review is complete.

Use /status to check your submission status anytime.
            """.strip()
            
            await self.bot.send_message(chat_id=user_id, text=message)
            logger.info(f"Submission confirmation sent to user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error sending submission confirmation: {e}")
            return False
    
    async def send_submission_status_update(self, user_id: int, submission_id: int, 
                                          status: SubmissionStatus, admin_notes: str = None,
                                          score: int = None) -> bool:
        """Send notification about submission status change."""
        try:
            status_emoji = {
                SubmissionStatus.APPROVED: "✅",
                SubmissionStatus.REJECTED: "❌",
                SubmissionStatus.NEEDS_REVISION: "🔄",
                SubmissionStatus.REVIEWING: "👀",
                SubmissionStatus.PENDING: "⏳"
            }
            
            status_text = {
                SubmissionStatus.APPROVED: "Approved",
                SubmissionStatus.REJECTED: "Rejected",
                SubmissionStatus.NEEDS_REVISION: "Needs Revision",
                SubmissionStatus.REVIEWING: "Under Review",
                SubmissionStatus.PENDING: "Pending"
            }
            
            emoji = status_emoji.get(status, "📋")
            status_name = status_text.get(status, status.value.title())
            
            message = f"""
{emoji} Submission Status Update

📋 Submission ID: #{submission_id}
📊 Status: {status_name}
⏰ Reviewed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """.strip()
            
            if score is not None:
                message += f"\n⭐ Score: {score}/10"
            
            if admin_notes:
                message += f"\n\n💬 Feedback:\n{admin_notes}"
            
            if status == SubmissionStatus.APPROVED:
                message += "\n\n🎉 Congratulations! Your submission has been approved."
            elif status == SubmissionStatus.NEEDS_REVISION:
                message += "\n\n📝 Please review the feedback and submit a revised version."
            elif status == SubmissionStatus.REJECTED:
                message += "\n\n😔 Unfortunately, your submission was not approved."
            
            await self.bot.send_message(chat_id=user_id, text=message)
            logger.info(f"Status update sent to user {user_id} for submission {submission_id}")
            return True
        except Exception as e:
            logger.error(f"Error sending status update: {e}")
            return False
    
    async def send_admin_notification(self, submission_id: int, candidate_name: str, 
                                    task_category: str, difficulty_level: str) -> bool:
        """Send notification to admins about new submission."""
        try:
            message = f"""
🆕 New Submission Received

📋 Submission ID: #{submission_id}
👤 Candidate: {candidate_name}
📂 Category: {task_category}
📊 Difficulty: {difficulty_level}
⏰ Submitted: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Use /admin to review this submission.
            """.strip()
            
            # Send to all admin users
            for admin_id in settings.ADMIN_USER_IDS:
                try:
                    await self.bot.send_message(chat_id=admin_id, text=message)
                    logger.info(f"Admin notification sent to {admin_id}")
                except Exception as e:
                    logger.error(f"Error sending admin notification to {admin_id}: {e}")
            
            return True
        except Exception as e:
            logger.error(f"Error sending admin notification: {e}")
            return False
    
    async def send_help_message(self, user_id: int, is_admin: bool = False) -> bool:
        """Send help message with available commands."""
        try:
            message = """
🤖 Bot Commands

📝 For Candidates:
• /start - Begin test task submission
• /help - Show this help message
• /status - Check your submission status
• /cancel - Cancel current operation

            """.strip()
            
            if is_admin:
                message += """

👨‍💼 For Admins:
• /admin - Access admin panel
• /stats - View bot statistics
• /export - Export submission data
            """.strip()
            
            message += """

💡 Tips:
• Make sure to provide detailed descriptions
• Upload relevant files when requested
• Include repository links if applicable
• Be honest about time spent and challenges
            """.strip()
            
            await self.bot.send_message(chat_id=user_id, text=message)
            logger.info(f"Help message sent to user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error sending help message: {e}")
            return False
    
    async def send_error_message(self, user_id: int, error_message: str) -> bool:
        """Send error message to user."""
        try:
            message = f"""
❌ Oops! Something went wrong

{error_message}

Please try again or contact support if the problem persists.
            """.strip()
            
            await self.bot.send_message(chat_id=user_id, text=message)
            logger.info(f"Error message sent to user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error sending error message: {e}")
            return False
    
    async def send_reminder_message(self, user_id: int, candidate_name: str, 
                                  days_inactive: int) -> bool:
        """Send reminder message to inactive candidates."""
        try:
            message = f"""
👋 Hi {candidate_name}!

It's been {days_inactive} days since you last interacted with the bot. 

If you're still interested in submitting a test task, use /start to begin the process.

If you have any questions, feel free to use /help for assistance.
            """.strip()
            
            await self.bot.send_message(chat_id=user_id, text=message)
            logger.info(f"Reminder message sent to user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error sending reminder message: {e}")
            return False
