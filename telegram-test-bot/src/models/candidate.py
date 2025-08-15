from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class Candidate(BaseModel):
    """Model representing a job candidate."""
    
    id: int = Field(..., description="Telegram user ID")
    username: Optional[str] = Field(None, description="Telegram username")
    first_name: str = Field(..., description="Candidate's first name")
    last_name: Optional[str] = Field(None, description="Candidate's last name")
    email: Optional[str] = Field(None, description="Candidate's email address")
    phone: Optional[str] = Field(None, description="Candidate's phone number")
    experience_years: Optional[int] = Field(None, description="Years of experience")
    current_position: Optional[str] = Field(None, description="Current job position")
    company: Optional[str] = Field(None, description="Current company")
    linkedin: Optional[str] = Field(None, description="LinkedIn profile URL")
    github: Optional[str] = Field(None, description="GitHub profile URL")
    portfolio: Optional[str] = Field(None, description="Portfolio website URL")
    created_at: datetime = Field(default_factory=datetime.now, description="Registration date")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update date")
    is_active: bool = Field(default=True, description="Whether the candidate is active")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    def to_dict(self) -> dict:
        """Convert model to dictionary for database storage."""
        return {
            'id': self.id,
            'username': self.username,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email': self.email,
            'phone': self.phone,
            'experience_years': self.experience_years,
            'current_position': self.current_position,
            'company': self.company,
            'linkedin': self.linkedin,
            'github': self.github,
            'portfolio': self.portfolio,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'is_active': self.is_active
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Candidate':
        """Create model from dictionary."""
        if 'created_at' in data and isinstance(data['created_at'], str):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if 'updated_at' in data and isinstance(data['updated_at'], str):
            data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        return cls(**data)
