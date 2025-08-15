from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

class Task(BaseModel):
    """Model representing an available test task."""
    
    id: Optional[int] = Field(None, description="Task ID")
    title: str = Field(..., description="Task title")
    category: str = Field(..., description="Task category")
    difficulty_level: str = Field(..., description="Difficulty level")
    description: str = Field(..., description="Detailed task description")
    requirements: List[str] = Field(default_factory=list, description="Task requirements")
    expected_deliverables: List[str] = Field(default_factory=list, description="Expected deliverables")
    estimated_time: Optional[int] = Field(None, description="Estimated time in hours")
    technologies: List[str] = Field(default_factory=list, description="Required technologies")
    bonus_points: Optional[str] = Field(None, description="Bonus points description")
    created_at: datetime = Field(default_factory=datetime.now, description="Task creation date")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update date")
    is_active: bool = Field(default=True, description="Whether the task is available")
    max_submissions: Optional[int] = Field(None, description="Maximum number of submissions allowed")
    current_submissions: int = Field(default=0, description="Current number of submissions")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    def to_dict(self) -> dict:
        """Convert model to dictionary for database storage."""
        return {
            'id': self.id,
            'title': self.title,
            'category': self.category,
            'difficulty_level': self.difficulty_level,
            'description': self.description,
            'requirements': ','.join(self.requirements),
            'expected_deliverables': ','.join(self.expected_deliverables),
            'estimated_time': self.estimated_time,
            'technologies': ','.join(self.technologies),
            'bonus_points': self.bonus_points,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'is_active': self.is_active,
            'max_submissions': self.max_submissions,
            'current_submissions': self.current_submissions
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Task':
        """Create model from dictionary."""
        # Convert comma-separated strings back to lists
        if 'requirements' in data and isinstance(data['requirements'], str):
            data['requirements'] = [req.strip() for req in data['requirements'].split(',') if req.strip()]
        
        if 'expected_deliverables' in data and isinstance(data['expected_deliverables'], str):
            data['expected_deliverables'] = [deliv.strip() for deliv in data['expected_deliverables'].split(',') if deliv.strip()]
        
        if 'technologies' in data and isinstance(data['technologies'], str):
            data['technologies'] = [tech.strip() for tech in data['technologies'].split(',') if tech.strip()]
        
        # Convert datetime strings
        if 'created_at' in data and isinstance(data['created_at'], str):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if 'updated_at' in data and isinstance(data['updated_at'], str):
            data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        
        return cls(**data)
    
    def is_available(self) -> bool:
        """Check if the task is available for submission."""
        if not self.is_active:
            return False
        
        if self.max_submissions and self.current_submissions >= self.max_submissions:
            return False
        
        return True
