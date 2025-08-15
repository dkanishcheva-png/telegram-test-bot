#!/usr/bin/env python3
"""
Basic tests for the Telegram Test Task Collection Bot
"""

import pytest
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.settings import settings
from src.models.candidate import Candidate
from src.models.submission import Submission, SubmissionStatus
from src.models.task import Task
from src.utils.validators import Validators
from src.utils.conversation_state import ConversationState, StateManager

class TestModels:
    """Test data models."""
    
    def test_candidate_creation(self):
        """Test candidate model creation."""
        candidate = Candidate(
            id=123456789,
            username="testuser",
            first_name="John",
            last_name="Doe",
            email="john@example.com"
        )
        
        assert candidate.id == 123456789
        assert candidate.username == "testuser"
        assert candidate.first_name == "John"
        assert candidate.last_name == "Doe"
        assert candidate.email == "john@example.com"
    
    def test_submission_creation(self):
        """Test submission model creation."""
        submission = Submission(
            candidate_id=123456789,
            task_category="Frontend",
            difficulty_level="Middle",
            task_description="Build a React app",
            solution_approach="Used React hooks and functional components",
            technologies_used=["React", "JavaScript", "CSS"]
        )
        
        assert submission.candidate_id == 123456789
        assert submission.task_category == "Frontend"
        assert submission.difficulty_level == "Middle"
        assert submission.status == SubmissionStatus.PENDING
        assert len(submission.technologies_used) == 3
    
    def test_task_creation(self):
        """Test task model creation."""
        task = Task(
            title="Build a Todo App",
            category="Frontend",
            difficulty_level="Junior",
            description="Create a simple todo application",
            requirements=["Use React", "Add/delete todos", "Mark as complete"],
            technologies=["React", "JavaScript", "CSS"]
        )
        
        assert task.title == "Build a Todo App"
        assert task.category == "Frontend"
        assert task.difficulty_level == "Junior"
        assert len(task.requirements) == 3
        assert task.is_available()

class TestValidators:
    """Test validation functions."""
    
    def test_email_validation(self):
        """Test email validation."""
        # Valid emails
        assert Validators.validate_email("test@example.com")[0] == True
        assert Validators.validate_email("user.name@domain.co.uk")[0] == True
        
        # Invalid emails
        assert Validators.validate_email("invalid-email")[0] == False
        assert Validators.validate_email("")[0] == False
    
    def test_phone_validation(self):
        """Test phone validation."""
        # Valid phones
        assert Validators.validate_phone("1234567890")[0] == True
        assert Validators.validate_phone("+1-234-567-8900")[0] == True
        
        # Invalid phones
        assert Validators.validate_phone("123")[0] == False  # Too short
        assert Validators.validate_phone("")[0] == False
    
    def test_name_validation(self):
        """Test name validation."""
        # Valid names
        assert Validators.validate_name("John Doe")[0] == True
        assert Validators.validate_name("Mary-Jane")[0] == True
        
        # Invalid names
        assert Validators.validate_name("A")[0] == False  # Too short
        assert Validators.validate_name("")[0] == False
    
    def test_score_validation(self):
        """Test score validation."""
        # Valid scores
        assert Validators.validate_score("5")[0] == True
        assert Validators.validate_score("10")[0] == True
        
        # Invalid scores
        assert Validators.validate_score("0")[0] == False
        assert Validators.validate_score("11")[0] == False
        assert Validators.validate_score("abc")[0] == False

class TestStateManager:
    """Test conversation state management."""
    
    def test_session_creation(self):
        """Test session creation."""
        manager = StateManager()
        user_id = 123456789
        
        session = manager.get_session(user_id)
        assert session.user_id == user_id
        assert session.state == ConversationState.IDLE
    
    def test_state_transition(self):
        """Test state transitions."""
        manager = StateManager()
        user_id = 123456789
        
        # Initial state
        assert manager.get_state(user_id) == ConversationState.IDLE
        
        # Change state
        manager.update_state(user_id, ConversationState.COLLECTING_NAME)
        assert manager.get_state(user_id) == ConversationState.COLLECTING_NAME
    
    def test_data_storage(self):
        """Test data storage in sessions."""
        manager = StateManager()
        user_id = 123456789
        
        # Store data
        manager.set_data(user_id, "test_key", "test_value")
        assert manager.get_data(user_id, "test_key") == "test_value"
        
        # Test default value
        assert manager.get_data(user_id, "nonexistent", "default") == "default"
    
    def test_session_reset(self):
        """Test session reset."""
        manager = StateManager()
        user_id = 123456789
        
        # Set some state and data
        manager.update_state(user_id, ConversationState.COLLECTING_NAME)
        manager.set_data(user_id, "test_key", "test_value")
        
        # Reset session
        manager.reset_session(user_id)
        
        # Check reset
        assert manager.get_state(user_id) == ConversationState.IDLE
        assert manager.get_data(user_id, "test_key") is None

class TestSettings:
    """Test settings configuration."""
    
    def test_settings_loaded(self):
        """Test that settings are loaded."""
        assert hasattr(settings, 'BOT_TOKEN')
        assert hasattr(settings, 'ADMIN_USER_IDS')
        assert hasattr(settings, 'TASK_CATEGORIES')
        assert hasattr(settings, 'DIFFICULTY_LEVELS')
    
    def test_task_categories(self):
        """Test task categories configuration."""
        assert isinstance(settings.TASK_CATEGORIES, list)
        assert len(settings.TASK_CATEGORIES) > 0
    
    def test_difficulty_levels(self):
        """Test difficulty levels configuration."""
        assert isinstance(settings.DIFFICULTY_LEVELS, list)
        assert len(settings.DIFFICULTY_LEVELS) > 0

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
