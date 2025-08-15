import os
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application settings loaded from environment variables."""
    
    # Bot Configuration
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    BOT_NAME: str = os.getenv("BOT_NAME", "Test Task Collection Bot")
    WELCOME_MESSAGE: str = os.getenv("WELCOME_MESSAGE", "Welcome! I'm here to help you submit your test task.")
    
    # Admin Configuration
    ADMIN_USER_IDS: List[int] = [
        int(uid.strip()) for uid in os.getenv("ADMIN_USER_IDS", "").split(",") 
        if uid.strip().isdigit()
    ]
    
    # Database Configuration
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "data/bot_database.db")
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "logs/bot.log")
    
    # File Upload Configuration
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "20971520"))  # 20MB default
    ALLOWED_FILE_TYPES: List[str] = [
        ext.strip() for ext in os.getenv("ALLOWED_FILE_TYPES", "pdf,doc,docx,txt,zip").split(",")
    ]
    
    # Task Configuration
    TASK_CATEGORIES: List[str] = [
        cat.strip() for cat in os.getenv("TASK_CATEGORIES", "Frontend,Backend,Full Stack").split(",")
    ]
    
    DIFFICULTY_LEVELS: List[str] = [
        level.strip() for level in os.getenv("DIFFICULTY_LEVELS", "Junior,Middle,Senior").split(",")
    ]
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that all required settings are properly configured."""
        if not cls.BOT_TOKEN:
            raise ValueError("BOT_TOKEN is required")
        
        if not cls.ADMIN_USER_IDS:
            raise ValueError("At least one ADMIN_USER_ID is required")
        
        return True

# Global settings instance
settings = Settings()
