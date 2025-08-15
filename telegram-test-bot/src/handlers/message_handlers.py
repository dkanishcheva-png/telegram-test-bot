from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from loguru import logger

from config.settings import settings
from src.models.candidate import Candidate
from src.models.submission import Submission, SubmissionStatus
from src.utils.conversation_state import ConversationState
from src.utils.validators import Validators
from src.services.database import DatabaseService
from src.services.file_service import FileService
from src.services.notification_service import NotificationService

class MessageHandlers:
    """Handlers for text messages and file uploads."""
    
    def __init__(self, db_service: DatabaseService, file_service: FileService, 
                 notification_service: NotificationService, state_manager):
        self.db_service = db_service
        self.file_service = file_service
        self.notification_service = notification_service
        self.state_manager = state_manager
    
    async def handle_text_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages based on conversation state."""
        user = update.effective_user
        user_id = user.id
        text = update.message.text.strip()
        
        current_state = self.state_manager.get_state(user_id)
        
        logger.info(f"Text message from user {user_id} in state {current_state}: {text[:50]}...")
        
        # Route to appropriate handler based on state
        if current_state == ConversationState.COLLECTING_NAME:
            await self._handle_name_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_EMAIL:
            await self._handle_email_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_PHONE:
            await self._handle_phone_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_EXPERIENCE:
            await self._handle_experience_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_POSITION:
            await self._handle_position_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_COMPANY:
            await self._handle_company_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_LINKEDIN:
            await self._handle_linkedin_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_GITHUB:
            await self._handle_github_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_PORTFOLIO:
            await self._handle_portfolio_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_TASK_DESCRIPTION:
            await self._handle_task_description_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_SOLUTION_APPROACH:
            await self._handle_solution_approach_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_TECHNOLOGIES:
            await self._handle_technologies_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_TIME_SPENT:
            await self._handle_time_spent_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_CHALLENGES:
            await self._handle_challenges_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_IMPROVEMENTS:
            await self._handle_improvements_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_REPOSITORY_URL:
            await self._handle_repository_url_collection(update, context, text)
        elif current_state == ConversationState.COLLECTING_DEMO_URL:
            await self._handle_demo_url_collection(update, context, text)
        elif current_state == ConversationState.ADMIN_ADDING_NOTES:
            await self._handle_admin_notes_collection(update, context, text)
        elif current_state == ConversationState.ADMIN_SCORING:
            await self._handle_admin_scoring_collection(update, context, text)
        else:
            await self._handle_idle_message(update, context, text)
    
    async def handle_document(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle document uploads."""
        user = update.effective_user
        user_id = user.id
        document = update.message.document
        
        current_state = self.state_manager.get_state(user_id)
        
        if current_state != ConversationState.UPLOADING_FILES:
            await update.message.reply_text("❌ File uploads are only allowed during the file upload step. Use /start to begin a submission.")
            return
        
        # Validate file
        if not self.file_service.is_file_type_allowed(document.file_name):
            allowed_types = ", ".join(settings.ALLOWED_FILE_TYPES)
            await update.message.reply_text(f"❌ File type not allowed. Allowed types: {allowed_types}")
            return
        
        if not self.file_service.is_file_size_allowed(document.file_size):
            max_size_mb = self.file_service.get_file_size_mb(settings.MAX_FILE_SIZE)
            await update.message.reply_text(f"❌ File too large. Maximum size: {max_size_mb}MB")
            return
        
        # Download and save file
        try:
            file = await context.bot.get_file(document.file_id)
            file_data = await file.download_as_bytearray()
            
            file_path = await self.file_service.save_file(
                bytes(file_data), 
                document.file_name, 
                user_id
            )
            
            if file_path:
                # Add file path to session data
                current_files = self.state_manager.get_data(user_id, "uploaded_files", [])
                current_files.append(file_path)
                self.state_manager.set_data(user_id, "uploaded_files", current_files)
                
                await update.message.reply_text(f"✅ File '{document.file_name}' uploaded successfully!")
                
                # Ask if they want to upload more files
                keyboard = [
                    [InlineKeyboardButton("📁 Upload Another File", callback_data="upload_another")],
                    [InlineKeyboardButton("✅ Done Uploading", callback_data="done_uploading")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    "Do you want to upload another file?",
                    reply_markup=reply_markup
                )
            else:
                await update.message.reply_text("❌ Failed to save file. Please try again.")
        
        except Exception as e:
            logger.error(f"Error handling document upload: {e}")
            await update.message.reply_text("❌ Error uploading file. Please try again.")
    
    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle photo uploads."""
        user = update.effective_user
        user_id = user.id
        photo = update.message.photo[-1]  # Get the largest photo
        
        current_state = self.state_manager.get_state(user_id)
        
        if current_state != ConversationState.UPLOADING_FILES:
            await update.message.reply_text("❌ Photo uploads are only allowed during the file upload step. Use /start to begin a submission.")
            return
        
        # Validate file size
        if not self.file_service.is_file_size_allowed(photo.file_size):
            max_size_mb = self.file_service.get_file_size_mb(settings.MAX_FILE_SIZE)
            await update.message.reply_text(f"❌ Photo too large. Maximum size: {max_size_mb}MB")
            return
        
        # Download and save photo
        try:
            file = await context.bot.get_file(photo.file_id)
            file_data = await file.download_as_bytearray()
            
            file_name = f"photo_{user_id}_{photo.file_id[:8]}.jpg"
            file_path = await self.file_service.save_file(
                bytes(file_data), 
                file_name, 
                user_id
            )
            
            if file_path:
                # Add file path to session data
                current_files = self.state_manager.get_data(user_id, "uploaded_files", [])
                current_files.append(file_path)
                self.state_manager.set_data(user_id, "uploaded_files", current_files)
                
                await update.message.reply_text("✅ Photo uploaded successfully!")
                
                # Ask if they want to upload more files
                keyboard = [
                    [InlineKeyboardButton("📁 Upload Another File", callback_data="upload_another")],
                    [InlineKeyboardButton("✅ Done Uploading", callback_data="done_uploading")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    "Do you want to upload another file?",
                    reply_markup=reply_markup
                )
            else:
                await update.message.reply_text("❌ Failed to save photo. Please try again.")
        
        except Exception as e:
            logger.error(f"Error handling photo upload: {e}")
            await update.message.reply_text("❌ Error uploading photo. Please try again.")
    
    async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle callback queries for message handlers."""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        data = query.data
        
        if data == "upload_another":
            await query.edit_message_text("📁 Please upload your next file or photo.")
        elif data == "done_uploading":
            await self._proceed_to_confirmation(query, context)
        elif data == "confirm_submission":
            await self._finalize_submission(query, context)
        elif data == "edit_submission":
            await self._edit_submission(query, context)
    
    # Individual state handlers
    async def _handle_name_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle name collection."""
        user_id = update.effective_user.id
        
        # Validate name
        is_valid, message = Validators.validate_name(text)
        if not is_valid:
            await update.message.reply_text(f"❌ {message}\n\nPlease enter your full name:")
            return
        
        # Store name and update candidate
        candidate = self.db_service.get_candidate(user_id)
        if candidate:
            candidate.first_name = text
            self.db_service.update_candidate(candidate)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_EMAIL)
        await update.message.reply_text("📧 Please enter your email address:")
    
    async def _handle_email_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle email collection."""
        user_id = update.effective_user.id
        
        # Validate email
        is_valid, message = Validators.validate_email(text)
        if not is_valid:
            await update.message.reply_text(f"❌ {message}\n\nPlease enter your email address:")
            return
        
        # Store email and update candidate
        candidate = self.db_service.get_candidate(user_id)
        if candidate:
            candidate.email = text
            self.db_service.update_candidate(candidate)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_PHONE)
        await update.message.reply_text("📱 Please enter your phone number:")
    
    async def _handle_phone_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle phone collection."""
        user_id = update.effective_user.id
        
        # Validate phone
        is_valid, message = Validators.validate_phone(text)
        if not is_valid:
            await update.message.reply_text(f"❌ {message}\n\nPlease enter your phone number:")
            return
        
        # Store phone and update candidate
        candidate = self.db_service.get_candidate(user_id)
        if candidate:
            candidate.phone = text
            self.db_service.update_candidate(candidate)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_EXPERIENCE)
        await update.message.reply_text("💼 How many years of experience do you have? (Enter a number):")
    
    async def _handle_experience_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle experience collection."""
        user_id = update.effective_user.id
        
        # Validate experience
        is_valid, message = Validators.validate_experience_years(text)
        if not is_valid:
            await update.message.reply_text(f"❌ {message}\n\nPlease enter your years of experience:")
            return
        
        # Store experience and update candidate
        candidate = self.db_service.get_candidate(user_id)
        if candidate:
            candidate.experience_years = int(text)
            self.db_service.update_candidate(candidate)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_POSITION)
        await update.message.reply_text("👔 What is your current job position? (e.g., 'Software Engineer', 'Frontend Developer'):")
    
    async def _handle_position_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle position collection."""
        user_id = update.effective_user.id
        
        # Store position and update candidate
        candidate = self.db_service.get_candidate(user_id)
        if candidate:
            candidate.current_position = text
            self.db_service.update_candidate(candidate)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_COMPANY)
        await update.message.reply_text("🏢 What company do you work for? (Enter 'None' if not applicable):")
    
    async def _handle_company_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle company collection."""
        user_id = update.effective_user.id
        
        # Store company and update candidate
        candidate = self.db_service.get_candidate(user_id)
        if candidate:
            candidate.company = text if text.lower() != "none" else None
            self.db_service.update_candidate(candidate)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_LINKEDIN)
        await update.message.reply_text("🔗 Please enter your LinkedIn profile URL (or 'None' if not applicable):")
    
    async def _handle_linkedin_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle LinkedIn collection."""
        user_id = update.effective_user.id
        
        if text.lower() != "none":
            # Validate LinkedIn URL
            is_valid, message = Validators.validate_linkedin_url(text)
            if not is_valid:
                await update.message.reply_text(f"❌ {message}\n\nPlease enter your LinkedIn URL:")
                return
        
        # Store LinkedIn and update candidate
        candidate = self.db_service.get_candidate(user_id)
        if candidate:
            candidate.linkedin = text if text.lower() != "none" else None
            self.db_service.update_candidate(candidate)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_GITHUB)
        await update.message.reply_text("🐙 Please enter your GitHub profile URL (or 'None' if not applicable):")
    
    async def _handle_github_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle GitHub collection."""
        user_id = update.effective_user.id
        
        if text.lower() != "none":
            # Validate GitHub URL
            is_valid, message = Validators.validate_github_url(text)
            if not is_valid:
                await update.message.reply_text(f"❌ {message}\n\nPlease enter your GitHub URL:")
                return
        
        # Store GitHub and update candidate
        candidate = self.db_service.get_candidate(user_id)
        if candidate:
            candidate.github = text if text.lower() != "none" else None
            self.db_service.update_candidate(candidate)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_PORTFOLIO)
        await update.message.reply_text("🌐 Please enter your portfolio website URL (or 'None' if not applicable):")
    
    async def _handle_portfolio_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle portfolio collection."""
        user_id = update.effective_user.id
        
        if text.lower() != "none":
            # Validate portfolio URL
            is_valid, message = Validators.validate_url(text, "Portfolio URL")
            if not is_valid:
                await update.message.reply_text(f"❌ {message}\n\nPlease enter your portfolio URL:")
                return
        
        # Store portfolio and update candidate
        candidate = self.db_service.get_candidate(user_id)
        if candidate:
            candidate.portfolio = text if text.lower() != "none" else None
            self.db_service.update_candidate(candidate)
        
        # Move to task category selection
        self.state_manager.update_state(user_id, ConversationState.SELECTING_CATEGORY)
        
        # Create category selection keyboard
        keyboard = []
        for category in settings.TASK_CATEGORIES:
            keyboard.append([InlineKeyboardButton(category, callback_data=f"category_{category}")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "📂 Great! Now let's collect information about your test task.\n\nPlease select the task category:",
            reply_markup=reply_markup
        )
    
    async def _handle_task_description_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle task description collection."""
        user_id = update.effective_user.id
        
        # Validate task description
        is_valid, message = Validators.validate_task_description(text)
        if not is_valid:
            await update.message.reply_text(f"❌ {message}\n\nPlease provide your task description:")
            return
        
        # Store task description
        self.state_manager.set_data(user_id, "task_description", text)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_SOLUTION_APPROACH)
        await update.message.reply_text("🔧 Now, please describe your approach to solving this task:")
    
    async def _handle_solution_approach_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle solution approach collection."""
        user_id = update.effective_user.id
        
        # Validate solution approach
        is_valid, message = Validators.validate_solution_approach(text)
        if not is_valid:
            await update.message.reply_text(f"❌ {message}\n\nPlease describe your solution approach:")
            return
        
        # Store solution approach
        self.state_manager.set_data(user_id, "solution_approach", text)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_TECHNOLOGIES)
        await update.message.reply_text("💻 Please list the technologies you used (comma-separated, e.g., 'React, Node.js, MongoDB'):")
    
    async def _handle_technologies_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle technologies collection."""
        user_id = update.effective_user.id
        
        # Validate technologies
        is_valid, message = Validators.validate_technologies(text)
        if not is_valid:
            await update.message.reply_text(f"❌ {message}\n\nPlease list the technologies you used:")
            return
        
        # Store technologies
        self.state_manager.set_data(user_id, "technologies_used", text)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_TIME_SPENT)
        await update.message.reply_text("⏱️ How many hours did you spend on this task? (Enter a number):")
    
    async def _handle_time_spent_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle time spent collection."""
        user_id = update.effective_user.id
        
        # Validate time spent
        is_valid, message = Validators.validate_time_spent(text)
        if not is_valid:
            await update.message.reply_text(f"❌ {message}\n\nPlease enter the time spent in hours:")
            return
        
        # Store time spent
        self.state_manager.set_data(user_id, "time_spent", int(text))
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_CHALLENGES)
        await update.message.reply_text("🎯 What challenges did you face while working on this task? (Enter 'None' if no challenges):")
    
    async def _handle_challenges_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle challenges collection."""
        user_id = update.effective_user.id
        
        # Store challenges
        self.state_manager.set_data(user_id, "challenges_faced", text if text.lower() != "none" else None)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_IMPROVEMENTS)
        await update.message.reply_text("💡 What improvements would you suggest for this task? (Enter 'None' if no suggestions):")
    
    async def _handle_improvements_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle improvements collection."""
        user_id = update.effective_user.id
        
        # Store improvements
        self.state_manager.set_data(user_id, "improvements_suggested", text if text.lower() != "none" else None)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_REPOSITORY_URL)
        await update.message.reply_text("🔗 Please enter your Git repository URL (or 'None' if not applicable):")
    
    async def _handle_repository_url_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle repository URL collection."""
        user_id = update.effective_user.id
        
        if text.lower() != "none":
            # Validate repository URL
            is_valid, message = Validators.validate_url(text, "Repository URL")
            if not is_valid:
                await update.message.reply_text(f"❌ {message}\n\nPlease enter your repository URL:")
                return
        
        # Store repository URL
        self.state_manager.set_data(user_id, "repository_url", text if text.lower() != "none" else None)
        
        # Move to next step
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_DEMO_URL)
        await update.message.reply_text("🌐 Please enter your live demo URL (or 'None' if not applicable):")
    
    async def _handle_demo_url_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle demo URL collection."""
        user_id = update.effective_user.id
        
        if text.lower() != "none":
            # Validate demo URL
            is_valid, message = Validators.validate_url(text, "Demo URL")
            if not is_valid:
                await update.message.reply_text(f"❌ {message}\n\nPlease enter your demo URL:")
                return
        
        # Store demo URL
        self.state_manager.set_data(user_id, "demo_url", text if text.lower() != "none" else None)
        
        # Move to file upload
        self.state_manager.update_state(user_id, ConversationState.UPLOADING_FILES)
        self.state_manager.set_data(user_id, "uploaded_files", [])
        
        await update.message.reply_text("📁 Now you can upload files related to your submission (code, documentation, screenshots, etc.).\n\nSend files one by one, or type 'skip' to continue without uploading files.")
    
    async def _proceed_to_confirmation(self, query, context):
        """Proceed to submission confirmation."""
        user_id = query.from_user.id
        
        # Move to confirmation state
        self.state_manager.update_state(user_id, ConversationState.CONFIRMING_SUBMISSION)
        
        # Get all collected data
        session_data = self.state_manager.get_data(user_id, "all_data", {})
        
        # Create confirmation message
        message = self._create_confirmation_message(user_id, session_data)
        
        keyboard = [
            [InlineKeyboardButton("✅ Confirm Submission", callback_data="confirm_submission")],
            [InlineKeyboardButton("✏️ Edit Information", callback_data="edit_submission")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    async def _finalize_submission(self, query, context):
        """Finalize the submission."""
        user_id = query.from_user.id
        
        try:
            # Get all collected data
            session_data = self.state_manager.get_data(user_id, "all_data", {})
            
            # Create submission
            submission = Submission(
                candidate_id=user_id,
                task_category=session_data.get("task_category"),
                difficulty_level=session_data.get("difficulty_level"),
                task_description=session_data.get("task_description"),
                solution_approach=session_data.get("solution_approach"),
                technologies_used=session_data.get("technologies_used", "").split(","),
                time_spent=session_data.get("time_spent"),
                challenges_faced=session_data.get("challenges_faced"),
                improvements_suggested=session_data.get("improvements_suggested"),
                file_paths=session_data.get("uploaded_files", []),
                repository_url=session_data.get("repository_url"),
                live_demo_url=session_data.get("demo_url")
            )
            
            # Save submission
            submission_id = self.db_service.create_submission(submission)
            
            if submission_id:
                # Send confirmation
                await self.notification_service.send_submission_confirmation(user_id, submission_id)
                
                # Send admin notification
                candidate = self.db_service.get_candidate(user_id)
                candidate_name = f"{candidate.first_name} {candidate.last_name or ''}".strip() if candidate else "Unknown"
                await self.notification_service.send_admin_notification(
                    submission_id, candidate_name, submission.task_category, submission.difficulty_level
                )
                
                # Reset session
                self.state_manager.reset_session(user_id)
                
                await query.edit_message_text("🎉 Your submission has been successfully submitted! You'll receive a notification when it's reviewed.")
            else:
                await query.edit_message_text("❌ Failed to submit. Please try again or contact support.")
        
        except Exception as e:
            logger.error(f"Error finalizing submission: {e}")
            await query.edit_message_text("❌ An error occurred while submitting. Please try again.")
    
    def _create_confirmation_message(self, user_id: int, session_data: dict) -> str:
        """Create confirmation message with all collected data."""
        message = """
📋 Submission Confirmation

Please review your information before submitting:

        """.strip()
        
        # Add all the collected data
        if session_data.get("task_category"):
            message += f"\n📂 Category: {session_data['task_category']}"
        if session_data.get("difficulty_level"):
            message += f"\n📊 Difficulty: {session_data['difficulty_level']}"
        if session_data.get("task_description"):
            message += f"\n📝 Task Description: {session_data['task_description'][:100]}..."
        if session_data.get("solution_approach"):
            message += f"\n🔧 Solution Approach: {session_data['solution_approach'][:100]}..."
        if session_data.get("technologies_used"):
            message += f"\n💻 Technologies: {session_data['technologies_used']}"
        if session_data.get("time_spent"):
            message += f"\n⏱️ Time Spent: {session_data['time_spent']} hours"
        if session_data.get("repository_url"):
            message += f"\n🔗 Repository: {session_data['repository_url']}"
        if session_data.get("demo_url"):
            message += f"\n🌐 Demo: {session_data['demo_url']}"
        
        uploaded_files = session_data.get("uploaded_files", [])
        if uploaded_files:
            message += f"\n📁 Files: {len(uploaded_files)} file(s) uploaded"
        
        message += "\n\nIs this information correct?"
        
        return message
    
    async def _handle_idle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle messages when user is in idle state."""
        await update.message.reply_text(
            "🤖 Use /start to begin submitting a test task, or /help to see available commands."
        )
    
    async def _handle_admin_notes_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle admin notes collection."""
        user_id = update.effective_user.id
        
        if user_id not in settings.ADMIN_USER_IDS:
            await update.message.reply_text("❌ Access denied. Admin privileges required.")
            return
        
        # Store admin notes
        self.state_manager.set_data(user_id, "admin_notes", text)
        
        # Move to scoring
        self.state_manager.update_state(user_id, ConversationState.ADMIN_SCORING)
        await update.message.reply_text("⭐ Please enter a score for this submission (1-10):")
    
    async def _handle_admin_scoring_collection(self, update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
        """Handle admin scoring collection."""
        user_id = update.effective_user.id
        
        if user_id not in settings.ADMIN_USER_IDS:
            await update.message.reply_text("❌ Access denied. Admin privileges required.")
            return
        
        # Validate score
        is_valid, message = Validators.validate_score(text)
        if not is_valid:
            await update.message.reply_text(f"❌ {message}\n\nPlease enter a score (1-10):")
            return
        
        # Get submission ID
        submission_id = self.state_manager.get_data(user_id, "reviewing_submission_id")
        admin_notes = self.state_manager.get_data(user_id, "admin_notes")
        score = int(text)
        
        # Update submission (this will be handled by admin handlers)
        # For now, just reset the session
        self.state_manager.reset_session(user_id)
        
        await update.message.reply_text(f"✅ Submission #{submission_id} has been reviewed and scored ({score}/10).")
    
    async def _edit_submission(self, query, context):
        """Handle submission editing."""
        user_id = query.from_user.id
        
        # Reset to beginning of submission process
        self.state_manager.reset_session(user_id)
        self.state_manager.update_state(user_id, ConversationState.COLLECTING_NAME)
        
        await query.edit_message_text("📝 Let's start over. Please enter your full name:")
