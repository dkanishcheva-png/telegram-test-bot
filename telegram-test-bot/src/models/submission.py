from datetime import datetime
from typing import Optional, List
from enum import Enum
from pydantic import BaseModel, Field

class SubmissionStatus(str, Enum):
    """Status of a test task submission."""
    PENDING = "pending"
    REVIEWING = "reviewing"
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_REVISION = "needs_revision"

class Submission(BaseModel):
    """Model representing a test task submission."""
    
    id: Optional[int] = Field(None, description="Submission ID")
    candidate_id: int = Field(..., description="Candidate's Telegram user ID")
    task_category: str = Field(..., description="Category of the test task")
    difficulty_level: str = Field(..., description="Difficulty level of the task")
    task_description: str = Field(..., description="Description of the completed task")
    solution_approach: str = Field(..., description="Candidate's approach to solving the task")
    technologies_used: List[str] = Field(default_factory=list, description="Technologies used in the solution")
    time_spent: Optional[int] = Field(None, description="Time spent on task in hours")
    challenges_faced: Optional[str] = Field(None, description="Challenges encountered during development")
    improvements_suggested: Optional[str] = Field(None, description="Suggested improvements")
    file_paths: List[str] = Field(default_factory=list, description="Paths to uploaded files")
    repository_url: Optional[str] = Field(None, description="Git repository URL if applicable")
    live_demo_url: Optional[str] = Field(None, description="Live demo URL if applicable")
    status: SubmissionStatus = Field(default=SubmissionStatus.PENDING, description="Current status")
    admin_notes: Optional[str] = Field(None, description="Admin notes and feedback")
    score: Optional[int] = Field(None, description="Score given by admin (1-10)")
    submitted_at: datetime = Field(default_factory=datetime.now, description="Submission timestamp")
    reviewed_at: Optional[datetime] = Field(None, description="Review timestamp")
    reviewed_by: Optional[int] = Field(None, description="Admin user ID who reviewed")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    def to_dict(self) -> dict:
        """Convert model to dictionary for database storage."""
        return {
            'id': self.id,
            'candidate_id': self.candidate_id,
            'task_category': self.task_category,
            'difficulty_level': self.difficulty_level,
            'task_description': self.task_description,
            'solution_approach': self.solution_approach,
            'technologies_used': ','.join(self.technologies_used),
            'time_spent': self.time_spent,
            'challenges_faced': self.challenges_faced,
            'improvements_suggested': self.improvements_suggested,
            'file_paths': ','.join(self.file_paths),
            'repository_url': self.repository_url,
            'live_demo_url': self.live_demo_url,
            'status': self.status.value,
            'admin_notes': self.admin_notes,
            'score': self.score,
            'submitted_at': self.submitted_at.isoformat(),
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'reviewed_by': self.reviewed_by
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Submission':
        """Create model from dictionary."""
        # Convert comma-separated strings back to lists
        if 'technologies_used' in data and isinstance(data['technologies_used'], str):
            data['technologies_used'] = [tech.strip() for tech in data['technologies_used'].split(',') if tech.strip()]
        
        if 'file_paths' in data and isinstance(data['file_paths'], str):
            data['file_paths'] = [path.strip() for path in data['file_paths'].split(',') if path.strip()]
        
        # Convert datetime strings
        if 'submitted_at' in data and isinstance(data['submitted_at'], str):
            data['submitted_at'] = datetime.fromisoformat(data['submitted_at'])
        if 'reviewed_at' in data and isinstance(data['reviewed_at'], str) and data['reviewed_at']:
            data['reviewed_at'] = datetime.fromisoformat(data['reviewed_at'])
        
        return cls(**data)
