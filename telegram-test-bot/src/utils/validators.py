import re
from typing import Optional, Tuple
from urllib.parse import urlparse

class Validators:
    """Validation utilities for user input."""
    
    @staticmethod
    def validate_email(email: str) -> Tuple[bool, str]:
        """Validate email address format."""
        if not email:
            return False, "Email cannot be empty"
        
        # Basic email regex pattern
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Please enter a valid email address"
        
        return True, "Email is valid"
    
    @staticmethod
    def validate_phone(phone: str) -> Tuple[bool, str]:
        """Validate phone number format."""
        if not phone:
            return False, "Phone number cannot be empty"
        
        # Remove all non-digit characters
        digits_only = re.sub(r'\D', '', phone)
        
        # Check if we have a reasonable number of digits (7-15)
        if len(digits_only) < 7 or len(digits_only) > 15:
            return False, "Please enter a valid phone number (7-15 digits)"
        
        return True, "Phone number is valid"
    
    @staticmethod
    def validate_experience_years(years: str) -> Tuple[bool, str]:
        """Validate years of experience."""
        if not years:
            return False, "Years of experience cannot be empty"
        
        try:
            years_int = int(years)
            if years_int < 0 or years_int > 50:
                return False, "Please enter a valid number of years (0-50)"
            return True, "Experience years is valid"
        except ValueError:
            return False, "Please enter a valid number"
    
    @staticmethod
    def validate_time_spent(hours: str) -> Tuple[bool, str]:
        """Validate time spent on task."""
        if not hours:
            return False, "Time spent cannot be empty"
        
        try:
            hours_int = int(hours)
            if hours_int < 1 or hours_int > 200:
                return False, "Please enter a valid number of hours (1-200)"
            return True, "Time spent is valid"
        except ValueError:
            return False, "Please enter a valid number"
    
    @staticmethod
    def validate_url(url: str, url_type: str = "URL") -> Tuple[bool, str]:
        """Validate URL format."""
        if not url:
            return False, f"{url_type} cannot be empty"
        
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        try:
            result = urlparse(url)
            if not result.scheme or not result.netloc:
                return False, f"Please enter a valid {url_type.lower()}"
            return True, f"{url_type} is valid"
        except Exception:
            return False, f"Please enter a valid {url_type.lower()}"
    
    @staticmethod
    def validate_github_url(url: str) -> Tuple[bool, str]:
        """Validate GitHub URL."""
        is_valid, message = Validators.validate_url(url, "GitHub URL")
        if not is_valid:
            return is_valid, message
        
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        # Check if it's a GitHub URL
        if 'github.com' not in url:
            return False, "Please enter a valid GitHub URL"
        
        return True, "GitHub URL is valid"
    
    @staticmethod
    def validate_linkedin_url(url: str) -> Tuple[bool, str]:
        """Validate LinkedIn URL."""
        is_valid, message = Validators.validate_url(url, "LinkedIn URL")
        if not is_valid:
            return is_valid, message
        
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        # Check if it's a LinkedIn URL
        if 'linkedin.com' not in url:
            return False, "Please enter a valid LinkedIn URL"
        
        return True, "LinkedIn URL is valid"
    
    @staticmethod
    def validate_name(name: str) -> Tuple[bool, str]:
        """Validate name format."""
        if not name:
            return False, "Name cannot be empty"
        
        if len(name.strip()) < 2:
            return False, "Name must be at least 2 characters long"
        
        if len(name.strip()) > 50:
            return False, "Name must be less than 50 characters"
        
        # Check for valid characters (letters, spaces, hyphens, apostrophes)
        if not re.match(r'^[a-zA-Z\s\'-]+$', name.strip()):
            return False, "Name can only contain letters, spaces, hyphens, and apostrophes"
        
        return True, "Name is valid"
    
    @staticmethod
    def validate_task_description(description: str) -> Tuple[bool, str]:
        """Validate task description."""
        if not description:
            return False, "Task description cannot be empty"
        
        if len(description.strip()) < 10:
            return False, "Task description must be at least 10 characters long"
        
        if len(description.strip()) > 2000:
            return False, "Task description must be less than 2000 characters"
        
        return True, "Task description is valid"
    
    @staticmethod
    def validate_solution_approach(approach: str) -> Tuple[bool, str]:
        """Validate solution approach description."""
        if not approach:
            return False, "Solution approach cannot be empty"
        
        if len(approach.strip()) < 10:
            return False, "Solution approach must be at least 10 characters long"
        
        if len(approach.strip()) > 2000:
            return False, "Solution approach must be less than 2000 characters"
        
        return True, "Solution approach is valid"
    
    @staticmethod
    def validate_technologies(technologies: str) -> Tuple[bool, str]:
        """Validate technologies list."""
        if not technologies:
            return False, "Technologies cannot be empty"
        
        # Split by comma and clean up
        tech_list = [tech.strip() for tech in technologies.split(',') if tech.strip()]
        
        if len(tech_list) == 0:
            return False, "Please enter at least one technology"
        
        if len(tech_list) > 20:
            return False, "Please enter no more than 20 technologies"
        
        # Check each technology
        for tech in tech_list:
            if len(tech) < 2:
                return False, "Each technology must be at least 2 characters long"
            if len(tech) > 50:
                return False, "Each technology must be less than 50 characters"
            if not re.match(r'^[a-zA-Z0-9\s\-\+\.\#]+$', tech):
                return False, "Technology names can only contain letters, numbers, spaces, hyphens, plus signs, dots, and hash symbols"
        
        return True, "Technologies are valid"
    
    @staticmethod
    def validate_score(score: str) -> Tuple[bool, str]:
        """Validate score (1-10)."""
        if not score:
            return False, "Score cannot be empty"
        
        try:
            score_int = int(score)
            if score_int < 1 or score_int > 10:
                return False, "Score must be between 1 and 10"
            return True, "Score is valid"
        except ValueError:
            return False, "Please enter a valid number"
    
    @staticmethod
    def validate_category(category: str, allowed_categories: list) -> Tuple[bool, str]:
        """Validate task category."""
        if not category:
            return False, "Category cannot be empty"
        
        if category not in allowed_categories:
            return False, f"Please select a valid category: {', '.join(allowed_categories)}"
        
        return True, "Category is valid"
    
    @staticmethod
    def validate_difficulty(difficulty: str, allowed_difficulties: list) -> Tuple[bool, str]:
        """Validate difficulty level."""
        if not difficulty:
            return False, "Difficulty level cannot be empty"
        
        if difficulty not in allowed_difficulties:
            return False, f"Please select a valid difficulty level: {', '.join(allowed_difficulties)}"
        
        return True, "Difficulty level is valid"
    
    @staticmethod
    def sanitize_input(text: str) -> str:
        """Sanitize user input to prevent injection attacks."""
        if not text:
            return ""
        
        # Remove potentially dangerous characters
        sanitized = re.sub(r'[<>"\']', '', text)
        
        # Limit length
        if len(sanitized) > 5000:
            sanitized = sanitized[:5000]
        
        return sanitized.strip()
    
    @staticmethod
    def format_phone_number(phone: str) -> str:
        """Format phone number for display."""
        if not phone:
            return ""
        
        # Remove all non-digit characters
        digits_only = re.sub(r'\D', '', phone)
        
        # Format based on length
        if len(digits_only) == 10:
            return f"({digits_only[:3]}) {digits_only[3:6]}-{digits_only[6:]}"
        elif len(digits_only) == 11 and digits_only[0] == '1':
            return f"+1 ({digits_only[1:4]}) {digits_only[4:7]}-{digits_only[7:]}"
        else:
            return phone  # Return original if can't format
