from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

class ConversationState(Enum):
    """States for the conversation flow."""
    IDLE = "idle"
    COLLECTING_NAME = "collecting_name"
    COLLECTING_EMAIL = "collecting_email"
    COLLECTING_PHONE = "collecting_phone"
    COLLECTING_EXPERIENCE = "collecting_experience"
    COLLECTING_POSITION = "collecting_position"
    COLLECTING_COMPANY = "collecting_company"
    COLLECTING_LINKEDIN = "collecting_linkedin"
    COLLECTING_GITHUB = "collecting_github"
    COLLECTING_PORTFOLIO = "collecting_portfolio"
    SELECTING_CATEGORY = "selecting_category"
    SELECTING_DIFFICULTY = "selecting_difficulty"
    COLLECTING_TASK_DESCRIPTION = "collecting_task_description"
    COLLECTING_SOLUTION_APPROACH = "collecting_solution_approach"
    COLLECTING_TECHNOLOGIES = "collecting_technologies"
    COLLECTING_TIME_SPENT = "collecting_time_spent"
    COLLECTING_CHALLENGES = "collecting_challenges"
    COLLECTING_IMPROVEMENTS = "collecting_improvements"
    COLLECTING_REPOSITORY_URL = "collecting_repository_url"
    COLLECTING_DEMO_URL = "collecting_demo_url"
    UPLOADING_FILES = "uploading_files"
    CONFIRMING_SUBMISSION = "confirming_submission"
    ADMIN_REVIEWING = "admin_reviewing"
    ADMIN_ADDING_NOTES = "admin_adding_notes"
    ADMIN_SCORING = "admin_scoring"

@dataclass
class UserSession:
    """User session data for conversation state management."""
    user_id: int
    state: ConversationState = ConversationState.IDLE
    data: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    is_active: bool = True
    
    def update_state(self, new_state: ConversationState):
        """Update the conversation state."""
        self.state = new_state
        self.updated_at = datetime.now()
    
    def set_data(self, key: str, value: Any):
        """Set data in the session."""
        self.data[key] = value
        self.updated_at = datetime.now()
    
    def get_data(self, key: str, default: Any = None) -> Any:
        """Get data from the session."""
        return self.data.get(key, default)
    
    def clear_data(self):
        """Clear all session data."""
        self.data.clear()
        self.updated_at = datetime.now()
    
    def reset(self):
        """Reset session to idle state."""
        self.state = ConversationState.IDLE
        self.clear_data()
        self.updated_at = datetime.now()

class StateManager:
    """Manager for conversation states."""
    
    def __init__(self):
        self.sessions: Dict[int, UserSession] = {}
    
    def get_session(self, user_id: int) -> UserSession:
        """Get or create a user session."""
        if user_id not in self.sessions:
            self.sessions[user_id] = UserSession(user_id=user_id)
        return self.sessions[user_id]
    
    def update_state(self, user_id: int, state: ConversationState):
        """Update user's conversation state."""
        session = self.get_session(user_id)
        session.update_state(state)
    
    def set_data(self, user_id: int, key: str, value: Any):
        """Set data for a user."""
        session = self.get_session(user_id)
        session.set_data(key, value)
    
    def get_data(self, user_id: int, key: str, default: Any = None) -> Any:
        """Get data for a user."""
        session = self.get_session(user_id)
        return session.get_data(key, default)
    
    def get_state(self, user_id: int) -> ConversationState:
        """Get user's current state."""
        session = self.get_session(user_id)
        return session.state
    
    def reset_session(self, user_id: int):
        """Reset user's session."""
        if user_id in self.sessions:
            self.sessions[user_id].reset()
    
    def remove_session(self, user_id: int):
        """Remove user's session."""
        if user_id in self.sessions:
            del self.sessions[user_id]
    
    def is_in_state(self, user_id: int, state: ConversationState) -> bool:
        """Check if user is in a specific state."""
        return self.get_state(user_id) == state
    
    def is_in_any_state(self, user_id: int, states: list[ConversationState]) -> bool:
        """Check if user is in any of the specified states."""
        current_state = self.get_state(user_id)
        return current_state in states
    
    def get_active_sessions(self) -> Dict[int, UserSession]:
        """Get all active sessions."""
        return {uid: session for uid, session in self.sessions.items() if session.is_active}
    
    def cleanup_inactive_sessions(self, max_age_hours: int = 24):
        """Clean up sessions older than specified hours."""
        cutoff_time = datetime.now().timestamp() - (max_age_hours * 3600)
        inactive_users = []
        
        for user_id, session in self.sessions.items():
            if session.updated_at.timestamp() < cutoff_time:
                inactive_users.append(user_id)
        
        for user_id in inactive_users:
            self.remove_session(user_id)
        
        return len(inactive_users)
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get statistics about active sessions."""
        active_sessions = self.get_active_sessions()
        state_counts = {}
        
        for session in active_sessions.values():
            state_name = session.state.value
            state_counts[state_name] = state_counts.get(state_name, 0) + 1
        
        return {
            'total_sessions': len(active_sessions),
            'state_distribution': state_counts,
            'oldest_session': min([s.created_at for s in active_sessions.values()]) if active_sessions else None,
            'newest_session': max([s.created_at for s in active_sessions.values()]) if active_sessions else None
        }
