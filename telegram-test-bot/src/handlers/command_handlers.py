from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from loguru import logger

from config.settings import settings
from src.models.candidate import Candidate
from src.models.submission import SubmissionStatus
from src.utils.conversation_state import ConversationState, StateManager
from src.utils.validators import Validators
from src.services.database import DatabaseService
from src.services.notification_service import NotificationService

class CommandHandlers:
    """Handlers for bot commands."""
    
    def __init__(self, db_service: DatabaseService, notification_service: NotificationService, state_manager: StateManager):
        self.db_service = db_service
        self.notification_service = notification_service
        self.state_manager = state_manager
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        user = update.effective_user
        user_id = user.id
        
        logger.info(f"User {user_id} started the bot")
        
        # Check if user is admin
        is_admin = user_id in settings.ADMIN_USER_IDS
        
        # Get or create candidate
        candidate = self.db_service.get_candidate(user_id)
        if not candidate:
            # Create new candidate
            candidate = Candidate(
                id=user_id,
                username=user.username,
                first_name=user.first_name,
                last_name=user.last_name
            )
            self.db_service.create_candidate(candidate)
            
            # Send welcome message
            await self.notification_service.send_welcome_message(user_id, user.first_name)
        
        # Reset session state
        self.state_manager.reset_session(user_id)
        
        # Send main menu
        await self._send_main_menu(update, context, is_admin)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command."""
        user = update.effective_user
        user_id = user.id
        is_admin = user_id in settings.ADMIN_USER_IDS
        
        await self.notification_service.send_help_message(user_id, is_admin)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command to show submission status."""
        user = update.effective_user
        user_id = user.id
        
        # Get candidate submissions
        submissions = self.db_service.get_candidate_submissions(user_id)
        
        if not submissions:
            message = """
📋 No submissions found

You haven't submitted any test tasks yet. Use /start to begin your first submission.
            """.strip()
        else:
            message = f"""
📋 Your Submissions ({len(submissions)})

            """.strip()
            
            for i, submission in enumerate(submissions[:5], 1):  # Show last 5 submissions
                status_emoji = {
                    SubmissionStatus.PENDING: "⏳",
                    SubmissionStatus.REVIEWING: "👀",
                    SubmissionStatus.APPROVED: "✅",
                    SubmissionStatus.REJECTED: "❌",
                    SubmissionStatus.NEEDS_REVISION: "🔄"
                }
                
                emoji = status_emoji.get(submission.status, "📋")
                status_text = submission.status.value.replace('_', ' ').title()
                
                message += f"""
{i}. {emoji} #{submission.id} - {submission.task_category} ({submission.difficulty_level})
   Status: {status_text}
   Submitted: {submission.submitted_at.strftime('%Y-%m-%d %H:%M')}
                """.strip()
            
            if len(submissions) > 5:
                message += f"\n\n... and {len(submissions) - 5} more submissions"
        
        await update.message.reply_text(message)
    
    async def cancel_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /cancel command to cancel current operation."""
        user = update.effective_user
        user_id = user.id
        
        current_state = self.state_manager.get_state(user_id)
        
        if current_state == ConversationState.IDLE:
            await update.message.reply_text("❌ No active operation to cancel.")
            return
        
        # Reset session
        self.state_manager.reset_session(user_id)
        
        await update.message.reply_text("✅ Operation cancelled. You can start over with /start")
    
    async def admin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /admin command for admin panel."""
        user = update.effective_user
        user_id = user.id
        
        if user_id not in settings.ADMIN_USER_IDS:
            await update.message.reply_text("❌ Access denied. Admin privileges required.")
            return
        
        await self._send_admin_menu(update, context)
    
    async def _send_main_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE, is_admin: bool = False):
        """Send main menu with available options."""
        keyboard = [
            [InlineKeyboardButton("📝 Submit Test Task", callback_data="submit_task")],
            [InlineKeyboardButton("📋 Check Status", callback_data="check_status")],
            [InlineKeyboardButton("❓ Help", callback_data="help")]
        ]
        
        if is_admin:
            keyboard.append([InlineKeyboardButton("👨‍💼 Admin Panel", callback_data="admin_panel")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message = f"""
🤖 Welcome to the Test Task Collection Bot!

I'm here to help you submit your test assignments. Choose an option below:

• 📝 Submit Test Task - Start a new submission
• 📋 Check Status - View your submission status
• ❓ Help - Get help and see available commands
        """.strip()
        
        if is_admin:
            message += "\n\n👨‍💼 Admin Panel - Manage submissions and candidates"
        
        await update.message.reply_text(message, reply_markup=reply_markup)
    
    async def _send_admin_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send admin menu with admin options."""
        # Get statistics
        pending_submissions = self.db_service.get_pending_submissions()
        session_stats = self.state_manager.get_session_stats()
        
        keyboard = [
            [InlineKeyboardButton(f"📋 Review Submissions ({len(pending_submissions)})", callback_data="review_submissions")],
            [InlineKeyboardButton("📊 View Statistics", callback_data="view_stats")],
            [InlineKeyboardButton("👥 Manage Candidates", callback_data="manage_candidates")],
            [InlineKeyboardButton("📁 Manage Tasks", callback_data="manage_tasks")],
            [InlineKeyboardButton("📤 Export Data", callback_data="export_data")]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message = f"""
👨‍💼 Admin Panel

📊 Quick Stats:
• Pending Submissions: {len(pending_submissions)}
• Active Sessions: {session_stats.get('total_sessions', 0)}

Choose an option below:
        """.strip()
        
        await update.message.reply_text(message, reply_markup=reply_markup)
    
    async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries from inline keyboards."""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        data = query.data
        
        logger.info(f"Callback query from user {user_id}: {data}")
        
        if data == "submit_task":
            await self._start_submission_process(query, context)
        elif data == "check_status":
            await self._show_status(query, context)
        elif data == "help":
            await self._show_help(query, context)
        elif data == "admin_panel":
            await self._show_admin_panel(query, context)
        elif data == "review_submissions":
            await self._show_pending_submissions(query, context)
        elif data == "view_stats":
            await self._show_statistics(query, context)
        elif data == "manage_candidates":
            await self._show_candidate_management(query, context)
        elif data == "manage_tasks":
            await self._show_task_management(query, context)
        elif data == "export_data":
            await self._export_data(query, context)
        elif data.startswith("category_"):
            category = data.replace("category_", "")
            await self._handle_category_selection(query, context, category)
        elif data.startswith("difficulty_"):
            difficulty = data.replace("difficulty_", "")
            await self._handle_difficulty_selection(query, context, difficulty)
        elif data.startswith("review_"):
            submission_id = int(data.replace("review_", ""))
            await self._start_review_process(query, context, submission_id)
    
    async def _start_submission_process(self, query, context):
        """Start the submission process."""
        user_id = query.from_user.id
        
        # Check if user is already in a submission process
        current_state = self.state_manager.get_state(user_id)
        if current_state != ConversationState.IDLE:
            await query.edit_message_text("⚠️ You already have an active submission process. Use /cancel to start over.")
            return
        
        # Start collecting candidate information
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_NAME)
        
        message = """
📝 Let's start your test task submission!

First, I need to collect some information about you.

Please enter your full name:
        """.strip()
        
        await query.edit_message_text(message)
    
    async def _show_status(self, query, context):
        """Show submission status."""
        user_id = query.from_user.id
        submissions = self.db_service.get_candidate_submissions(user_id)
        
        if not submissions:
            message = "📋 No submissions found. Use /start to begin your first submission."
        else:
            message = f"📋 Your Submissions ({len(submissions)})\n\n"
            for i, submission in enumerate(submissions[:3], 1):
                status_emoji = {
                    SubmissionStatus.PENDING: "⏳",
                    SubmissionStatus.REVIEWING: "👀",
                    SubmissionStatus.APPROVED: "✅",
                    SubmissionStatus.REJECTED: "❌",
                    SubmissionStatus.NEEDS_REVISION: "🔄"
                }
                emoji = status_emoji.get(submission.status, "📋")
                status_text = submission.status.value.replace('_', ' ').title()
                
                message += f"{i}. {emoji} #{submission.id} - {status_text}\n"
        
        keyboard = [[InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _show_help(self, query, context):
        """Show help information."""
        user_id = query.from_user.id
        is_admin = user_id in settings.ADMIN_USER_IDS
        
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
        
        keyboard = [[InlineKeyboardButton("🔙 Back to Menu", callback_data="back_to_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _show_admin_panel(self, query, context):
        """Show admin panel."""
        user_id = query.from_user.id
        
        if user_id not in settings.ADMIN_USER_IDS:
            await query.edit_message_text("❌ Access denied. Admin privileges required.")
            return
        
        await self._send_admin_menu_for_query(query, context)
    
    async def _send_admin_menu_for_query(self, query, context):
        """Send admin menu for callback query."""
        pending_submissions = self.db_service.get_pending_submissions()
        session_stats = self.state_manager.get_session_stats()
        
        keyboard = [
            [InlineKeyboardButton(f"📋 Review Submissions ({len(pending_submissions)})", callback_data="review_submissions")],
            [InlineKeyboardButton("📊 View Statistics", callback_data="view_stats")],
            [InlineKeyboardButton("👥 Manage Candidates", callback_data="manage_candidates")],
            [InlineKeyboardButton("📁 Manage Tasks", callback_data="manage_tasks")],
            [InlineKeyboardButton("📤 Export Data", callback_data="export_data")]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message = f"""
👨‍💼 Admin Panel

📊 Quick Stats:
• Pending Submissions: {len(pending_submissions)}
• Active Sessions: {session_stats.get('total_sessions', 0)}

Choose an option below:
        """.strip()
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _show_pending_submissions(self, query, context):
        """Show pending submissions for review."""
        pending_submissions = self.db_service.get_pending_submissions()
        
        if not pending_submissions:
            message = "📋 No pending submissions to review."
            keyboard = [[InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")]]
        else:
            message = f"📋 Pending Submissions ({len(pending_submissions)})\n\n"
            keyboard = []
            
            for submission in pending_submissions[:10]:  # Show first 10
                candidate = self.db_service.get_candidate(submission.candidate_id)
                candidate_name = f"{candidate.first_name} {candidate.last_name or ''}".strip() if candidate else "Unknown"
                
                message += f"#{submission.id} - {candidate_name}\n"
                message += f"Category: {submission.task_category} ({submission.difficulty_level})\n"
                message += f"Submitted: {submission.submitted_at.strftime('%Y-%m-%d %H:%M')}\n\n"
                
                keyboard.append([InlineKeyboardButton(f"Review #{submission.id}", callback_data=f"review_{submission.id}")])
            
            keyboard.append([InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _show_statistics(self, query, context):
        """Show bot statistics."""
        pending_submissions = self.db_service.get_pending_submissions()
        session_stats = self.state_manager.get_session_stats()
        
        message = f"""
📊 Bot Statistics

📋 Submissions:
• Pending Review: {len(pending_submissions)}

👥 Sessions:
• Active Sessions: {session_stats.get('total_sessions', 0)}
• State Distribution: {session_stats.get('state_distribution', {})}
        """.strip()
        
        keyboard = [[InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _show_candidate_management(self, query, context):
        """Show candidate management options."""
        message = """
👥 Candidate Management

Choose an option:
        """.strip()
        
        keyboard = [
            [InlineKeyboardButton("📋 View All Candidates", callback_data="view_candidates")],
            [InlineKeyboardButton("🔍 Search Candidates", callback_data="search_candidates")],
            [InlineKeyboardButton("📊 Candidate Statistics", callback_data="candidate_stats")]
        ]
        keyboard.append([InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _show_task_management(self, query, context):
        """Show task management options."""
        message = """
📁 Task Management

Choose an option:
        """.strip()
        
        keyboard = [
            [InlineKeyboardButton("📋 View All Tasks", callback_data="view_tasks")],
            [InlineKeyboardButton("➕ Add New Task", callback_data="add_task")],
            [InlineKeyboardButton("✏️ Edit Tasks", callback_data="edit_tasks")]
        ]
        keyboard.append([InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _export_data(self, query, context):
        """Export data functionality."""
        message = """
📤 Export Data

This feature will be implemented soon.
        """.strip()
        
        keyboard = [[InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_panel")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _handle_category_selection(self, query, context, category):
        """Handle category selection."""
        user_id = query.from_user.id
        
        # Validate category
        is_valid, message = Validators.validate_category(category, settings.TASK_CATEGORIES)
        if not is_valid:
            await query.edit_message_text(f"❌ {message}")
            return
        
        # Store category and move to difficulty selection
        self.state_manager.set_data(user_id, "task_category", category)
        self.state_manager.update_state(user_id, ConversationState.SELECTING_DIFFICULTY)
        
        # Create difficulty selection keyboard
        keyboard = []
        for difficulty in settings.DIFFICULTY_LEVELS:
            keyboard.append([InlineKeyboardButton(difficulty, callback_data=f"difficulty_{difficulty}")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        message = f"""
📊 Selected Category: {category}

Now, please select the difficulty level:
        """.strip()
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _handle_difficulty_selection(self, query, context, difficulty):
        """Handle difficulty selection."""
        user_id = query.from_user.id
        
        # Validate difficulty
        is_valid, message = Validators.validate_difficulty(difficulty, settings.DIFFICULTY_LEVELS)
        if not is_valid:
            await query.edit_message_text(f"❌ {message}")
            return
        
        # Store difficulty and move to task description
        self.state_manager.set_data(user_id, "difficulty_level", difficulty)
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_TASK_DESCRIPTION)
        
        message = f"""
📝 Selected: {self.state_manager.get_data(user_id, "task_category")} - {difficulty}

Now, please describe the task you completed. Be detailed and include:
• What the task was about
• What you built/implemented
• Key features and functionality
• Any specific requirements you met

Please provide your task description:
        """.strip()
        
        await query.edit_message_text(message)
    
    async def _start_review_process(self, query, context, submission_id):
        """Start the review process for a submission."""
        user_id = query.from_user.id
        
        if user_id not in settings.ADMIN_USER_IDS:
            await query.edit_message_text("❌ Access denied. Admin privileges required.")
            return
        
        # Get submission
        submission = self.db_service.get_submission(submission_id)
        if not submission:
            await query.edit_message_text("❌ Submission not found.")
            return
        
        # Set admin to review mode
        self.state_manager.update_state(user_id, ConversationState.ADMIN_REVIEWING)
        self.state_manager.set_data(user_id, "reviewing_submission_id", submission_id)
        
        # Get candidate info
        candidate = self.db_service.get_candidate(submission.candidate_id)
        candidate_name = f"{candidate.first_name} {candidate.last_name or ''}".strip() if candidate else "Unknown"
        
        message = f"""
👀 Reviewing Submission #{submission_id}

👤 Candidate: {candidate_name}
📂 Category: {submission.task_category}
📊 Difficulty: {submission.difficulty_level}
⏰ Submitted: {submission.submitted_at.strftime('%Y-%m-%d %H:%M:%S')}

📝 Task Description:
{submission.task_description}

🔧 Solution Approach:
{submission.solution_approach}

💻 Technologies: {', '.join(submission.technologies_used)}
⏱️ Time Spent: {submission.time_spent or 'Not specified'} hours

        """.strip()
        
        if submission.challenges_faced:
            message += f"\n🎯 Challenges: {submission.challenges_faced}"
        
        if submission.improvements_suggested:
            message += f"\n💡 Improvements: {submission.improvements_suggested}"
        
        keyboard = [
            [InlineKeyboardButton("✅ Approve", callback_data=f"approve_{submission_id}")],
            [InlineKeyboardButton("❌ Reject", callback_data=f"reject_{submission_id}")],
            [InlineKeyboardButton("🔄 Needs Revision", callback_data=f"revision_{submission_id}")],
            [InlineKeyboardButton("🔙 Back to Submissions", callback_data="review_submissions")]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(message, reply_markup=reply_markup)
