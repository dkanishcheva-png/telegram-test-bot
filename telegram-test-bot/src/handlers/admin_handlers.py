from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from loguru import logger

from config.settings import settings
from src.models.submission import SubmissionStatus
from src.utils.conversation_state import ConversationState
from src.utils.validators import Validators
from src.services.database import DatabaseService
from src.services.notification_service import NotificationService

class AdminHandlers:
    """Handlers for admin-specific functionality."""
    
    def __init__(self, db_service: DatabaseService, notification_service: NotificationService, state_manager):
        self.db_service = db_service
        self.notification_service = notification_service
        self.state_manager = state_manager
    
    async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle admin-specific callback queries."""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        data = query.data
        
        if user_id not in settings.ADMIN_USER_IDS:
            await query.edit_message_text("❌ Access denied. Admin privileges required.")
            return
        
        logger.info(f"Admin callback query from user {user_id}: {data}")
        
        if data.startswith("approve_"):
            submission_id = int(data.replace("approve_", ""))
            await self._approve_submission(query, context, submission_id)
        elif data.startswith("reject_"):
            submission_id = int(data.replace("reject_", ""))
            await self._reject_submission(query, context, submission_id)
        elif data.startswith("revision_"):
            submission_id = int(data.replace("revision_", ""))
            await self._request_revision(query, context, submission_id)
        elif data.startswith("score_"):
            submission_id = int(data.replace("score_", ""))
            await self._start_scoring(query, context, submission_id)
        elif data.startswith("view_candidates"):
            await self._show_candidates(query, context)
        elif data.startswith("search_candidates"):
            await self._show_search_candidates(query, context)
        elif data.startswith("candidate_stats"):
            await self._show_candidate_stats(query, context)
        elif data.startswith("view_tasks"):
            await self._show_tasks(query, context)
        elif data.startswith("add_task"):
            await self._start_add_task(query, context)
        elif data.startswith("edit_tasks"):
            await self._show_edit_tasks(query, context)
    
    async def _approve_submission(self, query, context, submission_id: int):
        """Approve a submission."""
        try:
            # Update submission status
            success = self.db_service.update_submission_status(
                submission_id, 
                SubmissionStatus.APPROVED,
                reviewed_by=query.from_user.id
            )
            
            if success:
                # Get submission and candidate info
                submission = self.db_service.get_submission(submission_id)
                if submission:
                    # Send notification to candidate
                    await self.notification_service.send_submission_status_update(
                        submission.candidate_id,
                        submission_id,
                        SubmissionStatus.APPROVED,
                        reviewed_by=query.from_user.id
                    )
                
                await query.edit_message_text(f"✅ Submission #{submission_id} has been approved!")
            else:
                await query.edit_message_text("❌ Failed to approve submission. Please try again.")
        
        except Exception as e:
            logger.error(f"Error approving submission: {e}")
            await query.edit_message_text("❌ An error occurred while approving the submission.")
    
    async def _reject_submission(self, query, context, submission_id: int):
        """Reject a submission."""
        try:
            # Set admin to notes collection mode
            self.state_manager.update_state(query.from_user.id, ConversationState.ADMIN_ADDING_NOTES)
            self.state_manager.set_data(query.from_user.id, "reviewing_submission_id", submission_id)
            self.state_manager.set_data(query.from_user.id, "rejection_reason", True)
            
            await query.edit_message_text(
                "📝 Please provide feedback for the rejection:\n\n"
                "Explain why the submission was rejected and what could be improved."
            )
        
        except Exception as e:
            logger.error(f"Error starting rejection process: {e}")
            await query.edit_message_text("❌ An error occurred. Please try again.")
    
    async def _request_revision(self, query, context, submission_id: int):
        """Request revision for a submission."""
        try:
            # Set admin to notes collection mode
            self.state_manager.update_state(query.from_user.id, ConversationState.ADMIN_ADDING_NOTES)
            self.state_manager.set_data(query.from_user.id, "reviewing_submission_id", submission_id)
            self.state_manager.set_data(query.from_user.id, "revision_request", True)
            
            await query.edit_message_text(
                "📝 Please provide feedback for the revision request:\n\n"
                "Explain what needs to be changed or improved in the submission."
            )
        
        except Exception as e:
            logger.error(f"Error starting revision process: {e}")
            await query.edit_message_text("❌ An error occurred. Please try again.")
    
    async def _start_scoring(self, query, context, submission_id: int):
        """Start the scoring process for a submission."""
        try:
            # Set admin to scoring mode
            self.state_manager.update_state(query.from_user.id, ConversationState.ADMIN_SCORING)
            self.state_manager.set_data(query.from_user.id, "reviewing_submission_id", submission_id)
            
            await query.edit_message_text(
                "⭐ Please enter a score for this submission (1-10):\n\n"
                "1 = Poor, 5 = Average, 10 = Excellent"
            )
        
        except Exception as e:
            logger.error(f"Error starting scoring process: {e}")
            await query.edit_message_text("❌ An error occurred. Please try again.")
    
    async def _show_candidates(self, query, context):
        """Show all candidates."""
        try:
            # This would require additional database methods to get all candidates
            # For now, show a placeholder
            message = """
👥 All Candidates

This feature will show a list of all candidates who have submitted test tasks.

            """.strip()
            
            keyboard = [[InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(message, reply_markup=reply_markup)
        
        except Exception as e:
            logger.error(f"Error showing candidates: {e}")
            await query.edit_message_text("❌ An error occurred while loading candidates.")
    
    async def _show_search_candidates(self, query, context):
        """Show candidate search interface."""
        try:
            message = """
🔍 Search Candidates

This feature will allow you to search for candidates by name, email, or other criteria.

            """.strip()
            
            keyboard = [[InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(message, reply_markup=reply_markup)
        
        except Exception as e:
            logger.error(f"Error showing search interface: {e}")
            await query.edit_message_text("❌ An error occurred while loading search interface.")
    
    async def _show_candidate_stats(self, query, context):
        """Show candidate statistics."""
        try:
            # Get some basic stats
            pending_submissions = self.db_service.get_pending_submissions()
            
            message = f"""
📊 Candidate Statistics

📋 Submissions:
• Pending Review: {len(pending_submissions)}

👥 Candidates:
• Total Candidates: (To be implemented)
• Active This Week: (To be implemented)
• Average Score: (To be implemented)

            """.strip()
            
            keyboard = [[InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(message, reply_markup=reply_markup)
        
        except Exception as e:
            logger.error(f"Error showing candidate stats: {e}")
            await query.edit_message_text("❌ An error occurred while loading statistics.")
    
    async def _show_tasks(self, query, context):
        """Show all available tasks."""
        try:
            # Get available tasks
            tasks = self.db_service.get_available_tasks()
            
            if not tasks:
                message = "📁 No tasks available."
            else:
                message = f"📁 Available Tasks ({len(tasks)})\n\n"
                for i, task in enumerate(tasks[:10], 1):  # Show first 10
                    message += f"{i}. {task.title}\n"
                    message += f"   Category: {task.category} ({task.difficulty_level})\n"
                    message += f"   Submissions: {task.current_submissions}\n\n"
                
                if len(tasks) > 10:
                    message += f"... and {len(tasks) - 10} more tasks"
            
            keyboard = [
                [InlineKeyboardButton("➕ Add New Task", callback_data="add_task")],
                [InlineKeyboardButton("✏️ Edit Tasks", callback_data="edit_tasks")],
                [InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(message, reply_markup=reply_markup)
        
        except Exception as e:
            logger.error(f"Error showing tasks: {e}")
            await query.edit_message_text("❌ An error occurred while loading tasks.")
    
    async def _start_add_task(self, query, context):
        """Start the process of adding a new task."""
        try:
            # This would start a conversation flow to collect task information
            # For now, show a placeholder
            message = """
➕ Add New Task

This feature will guide you through creating a new test task.

            """.strip()
            
            keyboard = [[InlineKeyboardButton("🔙 Back to Tasks", callback_data="view_tasks")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(message, reply_markup=reply_markup)
        
        except Exception as e:
            logger.error(f"Error starting add task: {e}")
            await query.edit_message_text("❌ An error occurred while starting task creation.")
    
    async def _show_edit_tasks(self, query, context):
        """Show interface for editing tasks."""
        try:
            message = """
✏️ Edit Tasks

This feature will allow you to edit existing test tasks.

            """.strip()
            
            keyboard = [[InlineKeyboardButton("🔙 Back to Tasks", callback_data="view_tasks")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(message, reply_markup=reply_markup)
        
        except Exception as e:
            logger.error(f"Error showing edit tasks: {e}")
            await query.edit_message_text("❌ An error occurred while loading edit interface.")
    
    async def handle_admin_text_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle admin text messages for review processes."""
        user = update.effective_user
        user_id = user.id
        text = update.message.text.strip()
        
        if user_id not in settings.ADMIN_USER_IDS:
            return
        
        current_state = self.state_manager.get_state(user_id)
        
        if current_state == ConversationState.ADMIN_ADDING_NOTES:
            await self._handle_admin_notes(update, context, text)
        elif current_state == ConversationState.ADMIN_SCORING:
            await self._handle_admin_scoring(update, context, text)
    
    async def _handle_admin_notes(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle admin notes for rejection or revision."""
        user_id = update.effective_user.id
        submission_id = self.state_manager.get_data(user_id, "reviewing_submission_id")
        is_rejection = self.state_manager.get_data(user_id, "rejection_reason", False)
        is_revision = self.state_manager.get_data(user_id, "revision_request", False)
        
        try:
            if is_rejection:
                # Update submission status to rejected
                success = self.db_service.update_submission_status(
                    submission_id,
                    SubmissionStatus.REJECTED,
                    admin_notes=text,
                    reviewed_by=user_id
                )
                
                if success:
                    # Get submission and notify candidate
                    submission = self.db_service.get_submission(submission_id)
                    if submission:
                        await self.notification_service.send_submission_status_update(
                            submission.candidate_id,
                            submission_id,
                            SubmissionStatus.REJECTED,
                            admin_notes=text
                        )
                    
                    await update.message.reply_text(f"❌ Submission #{submission_id} has been rejected with feedback.")
                else:
                    await update.message.reply_text("❌ Failed to reject submission. Please try again.")
            
            elif is_revision:
                # Update submission status to needs revision
                success = self.db_service.update_submission_status(
                    submission_id,
                    SubmissionStatus.NEEDS_REVISION,
                    admin_notes=text,
                    reviewed_by=user_id
                )
                
                if success:
                    # Get submission and notify candidate
                    submission = self.db_service.get_submission(submission_id)
                    if submission:
                        await self.notification_service.send_submission_status_update(
                            submission.candidate_id,
                            submission_id,
                            SubmissionStatus.NEEDS_REVISION,
                            admin_notes=text
                        )
                    
                    await update.message.reply_text(f"🔄 Submission #{submission_id} has been marked for revision with feedback.")
                else:
                    await update.message.reply_text("❌ Failed to mark submission for revision. Please try again.")
            
            # Reset admin session
            self.state_manager.reset_session(user_id)
        
        except Exception as e:
            logger.error(f"Error handling admin notes: {e}")
            await update.message.reply_text("❌ An error occurred while processing the feedback.")
    
    async def _handle_admin_scoring(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle admin scoring."""
        user_id = update.effective_user.id
        submission_id = self.state_manager.get_data(user_id, "reviewing_submission_id")
        
        try:
            # Validate score
            is_valid, message = Validators.validate_score(text)
            if not is_valid:
                await update.message.reply_text(f"❌ {message}\n\nPlease enter a score (1-10):")
                return
            
            score = int(text)
            
            # Update submission with score
            success = self.db_service.update_submission_status(
                submission_id,
                SubmissionStatus.APPROVED,  # Assume approved when scored
                score=score,
                reviewed_by=user_id
            )
            
            if success:
                # Get submission and notify candidate
                submission = self.db_service.get_submission(submission_id)
                if submission:
                    await self.notification_service.send_submission_status_update(
                        submission.candidate_id,
                        submission_id,
                        SubmissionStatus.APPROVED,
                        score=score
                    )
                
                await update.message.reply_text(f"✅ Submission #{submission_id} has been scored ({score}/10) and approved.")
            else:
                await update.message.reply_text("❌ Failed to score submission. Please try again.")
            
            # Reset admin session
            self.state_manager.reset_session(user_id)
        
        except Exception as e:
            logger.error(f"Error handling admin scoring: {e}")
            await update.message.reply_text("❌ An error occurred while processing the score.")
    
    async def export_submissions(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Export submissions data."""
        user = update.effective_user
        user_id = user.id
        
        if user_id not in settings.ADMIN_USER_IDS:
            await update.message.reply_text("❌ Access denied. Admin privileges required.")
            return
        
        try:
            # This would generate and send a CSV/Excel file with submission data
            # For now, show a placeholder
            await update.message.reply_text(
                "📤 Export functionality will be implemented soon.\n\n"
                "This will allow you to export submission data in various formats."
            )
        
        except Exception as e:
            logger.error(f"Error exporting submissions: {e}")
            await update.message.reply_text("❌ An error occurred while exporting data.")
    
    async def get_bot_statistics(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Get comprehensive bot statistics."""
        user = update.effective_user
        user_id = user.id
        
        if user_id not in settings.ADMIN_USER_IDS:
            await update.message.reply_text("❌ Access denied. Admin privileges required.")
            return
        
        try:
            # Get various statistics
            pending_submissions = self.db_service.get_pending_submissions()
            session_stats = self.state_manager.get_session_stats()
            
            message = f"""
📊 Bot Statistics

📋 Submissions:
• Pending Review: {len(pending_submissions)}

👥 Sessions:
• Active Sessions: {session_stats.get('total_sessions', 0)}
• State Distribution: {session_stats.get('state_distribution', {})}

⚙️ System:
• Bot Name: {settings.BOT_NAME}
• Admin Users: {len(settings.ADMIN_USER_IDS)}
• Allowed File Types: {', '.join(settings.ALLOWED_FILE_TYPES)}
• Max File Size: {settings.MAX_FILE_SIZE / (1024*1024):.1f}MB

            """.strip()
            
            await update.message.reply_text(message)
        
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            await update.message.reply_text("❌ An error occurred while retrieving statistics.")
