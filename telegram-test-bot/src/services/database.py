import sqlite3
import os
from typing import List, Optional, Dict, Any
from datetime import datetime
from loguru import logger

from config.settings import settings
from src.models.candidate import Candidate
from src.models.submission import Submission, SubmissionStatus
from src.models.task import Task

class DatabaseService:
    """Service for handling database operations."""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.DATABASE_PATH
        self._ensure_data_directory()
        self._init_database()
    
    def _ensure_data_directory(self):
        """Ensure the data directory exists."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def _init_database(self):
        """Initialize database tables."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create candidates table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS candidates (
                    id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT NOT NULL,
                    last_name TEXT,
                    email TEXT,
                    phone TEXT,
                    experience_years INTEGER,
                    current_position TEXT,
                    company TEXT,
                    linkedin TEXT,
                    github TEXT,
                    portfolio TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1
                )
            ''')
            
            # Create submissions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS submissions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    candidate_id INTEGER NOT NULL,
                    task_category TEXT NOT NULL,
                    difficulty_level TEXT NOT NULL,
                    task_description TEXT NOT NULL,
                    solution_approach TEXT NOT NULL,
                    technologies_used TEXT,
                    time_spent INTEGER,
                    challenges_faced TEXT,
                    improvements_suggested TEXT,
                    file_paths TEXT,
                    repository_url TEXT,
                    live_demo_url TEXT,
                    status TEXT DEFAULT 'pending',
                    admin_notes TEXT,
                    score INTEGER,
                    submitted_at TEXT NOT NULL,
                    reviewed_at TEXT,
                    reviewed_by INTEGER,
                    FOREIGN KEY (candidate_id) REFERENCES candidates (id)
                )
            ''')
            
            # Create tasks table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    category TEXT NOT NULL,
                    difficulty_level TEXT NOT NULL,
                    description TEXT NOT NULL,
                    requirements TEXT,
                    expected_deliverables TEXT,
                    estimated_time INTEGER,
                    technologies TEXT,
                    bonus_points TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    max_submissions INTEGER,
                    current_submissions INTEGER DEFAULT 0
                )
            ''')
            
            conn.commit()
            logger.info("Database initialized successfully")
    
    # Candidate operations
    def create_candidate(self, candidate: Candidate) -> bool:
        """Create a new candidate record."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO candidates 
                    (id, username, first_name, last_name, email, phone, experience_years,
                     current_position, company, linkedin, github, portfolio, created_at, updated_at, is_active)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    candidate.id, candidate.username, candidate.first_name, candidate.last_name,
                    candidate.email, candidate.phone, candidate.experience_years, candidate.current_position,
                    candidate.company, candidate.linkedin, candidate.github, candidate.portfolio,
                    candidate.created_at.isoformat(), candidate.updated_at.isoformat(), candidate.is_active
                ))
                conn.commit()
                logger.info(f"Created candidate: {candidate.id}")
                return True
        except Exception as e:
            logger.error(f"Error creating candidate: {e}")
            return False
    
    def get_candidate(self, candidate_id: int) -> Optional[Candidate]:
        """Get candidate by ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM candidates WHERE id = ?', (candidate_id,))
                row = cursor.fetchone()
                
                if row:
                    columns = [description[0] for description in cursor.description]
                    data = dict(zip(columns, row))
                    return Candidate.from_dict(data)
                return None
        except Exception as e:
            logger.error(f"Error getting candidate: {e}")
            return None
    
    def update_candidate(self, candidate: Candidate) -> bool:
        """Update candidate information."""
        try:
            candidate.updated_at = datetime.now()
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE candidates SET 
                    username = ?, first_name = ?, last_name = ?, email = ?, phone = ?,
                    experience_years = ?, current_position = ?, company = ?, linkedin = ?,
                    github = ?, portfolio = ?, updated_at = ?, is_active = ?
                    WHERE id = ?
                ''', (
                    candidate.username, candidate.first_name, candidate.last_name,
                    candidate.email, candidate.phone, candidate.experience_years,
                    candidate.current_position, candidate.company, candidate.linkedin,
                    candidate.github, candidate.portfolio, candidate.updated_at.isoformat(),
                    candidate.is_active, candidate.id
                ))
                conn.commit()
                logger.info(f"Updated candidate: {candidate.id}")
                return True
        except Exception as e:
            logger.error(f"Error updating candidate: {e}")
            return False
    
    # Submission operations
    def create_submission(self, submission: Submission) -> Optional[int]:
        """Create a new submission and return its ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO submissions 
                    (candidate_id, task_category, difficulty_level, task_description,
                     solution_approach, technologies_used, time_spent, challenges_faced,
                     improvements_suggested, file_paths, repository_url, live_demo_url,
                     status, admin_notes, score, submitted_at, reviewed_at, reviewed_by)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    submission.candidate_id, submission.task_category, submission.difficulty_level,
                    submission.task_description, submission.solution_approach,
                    ','.join(submission.technologies_used), submission.time_spent,
                    submission.challenges_faced, submission.improvements_suggested,
                    ','.join(submission.file_paths), submission.repository_url,
                    submission.live_demo_url, submission.status.value, submission.admin_notes,
                    submission.score, submission.submitted_at.isoformat(),
                    submission.reviewed_at.isoformat() if submission.reviewed_at else None,
                    submission.reviewed_by
                ))
                submission_id = cursor.lastrowid
                conn.commit()
                logger.info(f"Created submission: {submission_id}")
                return submission_id
        except Exception as e:
            logger.error(f"Error creating submission: {e}")
            return None
    
    def get_submission(self, submission_id: int) -> Optional[Submission]:
        """Get submission by ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM submissions WHERE id = ?', (submission_id,))
                row = cursor.fetchone()
                
                if row:
                    columns = [description[0] for description in cursor.description]
                    data = dict(zip(columns, row))
                    return Submission.from_dict(data)
                return None
        except Exception as e:
            logger.error(f"Error getting submission: {e}")
            return None
    
    def get_candidate_submissions(self, candidate_id: int) -> List[Submission]:
        """Get all submissions for a candidate."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM submissions WHERE candidate_id = ? ORDER BY submitted_at DESC', (candidate_id,))
                rows = cursor.fetchall()
                
                submissions = []
                columns = [description[0] for description in cursor.description]
                for row in rows:
                    data = dict(zip(columns, row))
                    submissions.append(Submission.from_dict(data))
                
                return submissions
        except Exception as e:
            logger.error(f"Error getting candidate submissions: {e}")
            return []
    
    def get_pending_submissions(self) -> List[Submission]:
        """Get all pending submissions for admin review."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM submissions WHERE status = ? ORDER BY submitted_at ASC', (SubmissionStatus.PENDING.value,))
                rows = cursor.fetchall()
                
                submissions = []
                columns = [description[0] for description in cursor.description]
                for row in rows:
                    data = dict(zip(columns, row))
                    submissions.append(Submission.from_dict(data))
                
                return submissions
        except Exception as e:
            logger.error(f"Error getting pending submissions: {e}")
            return []
    
    def update_submission_status(self, submission_id: int, status: SubmissionStatus, 
                               admin_notes: str = None, score: int = None, 
                               reviewed_by: int = None) -> bool:
        """Update submission status and admin feedback."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE submissions SET 
                    status = ?, admin_notes = ?, score = ?, reviewed_at = ?, reviewed_by = ?
                    WHERE id = ?
                ''', (
                    status.value, admin_notes, score, datetime.now().isoformat(),
                    reviewed_by, submission_id
                ))
                conn.commit()
                logger.info(f"Updated submission {submission_id} status to {status.value}")
                return True
        except Exception as e:
            logger.error(f"Error updating submission status: {e}")
            return False
    
    # Task operations
    def create_task(self, task: Task) -> Optional[int]:
        """Create a new task and return its ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO tasks 
                    (title, category, difficulty_level, description, requirements,
                     expected_deliverables, estimated_time, technologies, bonus_points,
                     created_at, updated_at, is_active, max_submissions, current_submissions)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    task.title, task.category, task.difficulty_level, task.description,
                    ','.join(task.requirements), ','.join(task.expected_deliverables),
                    task.estimated_time, ','.join(task.technologies), task.bonus_points,
                    task.created_at.isoformat(), task.updated_at.isoformat(),
                    task.is_active, task.max_submissions, task.current_submissions
                ))
                task_id = cursor.lastrowid
                conn.commit()
                logger.info(f"Created task: {task_id}")
                return task_id
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            return None
    
    def get_available_tasks(self, category: str = None, difficulty: str = None) -> List[Task]:
        """Get available tasks with optional filtering."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                query = 'SELECT * FROM tasks WHERE is_active = 1'
                params = []
                
                if category:
                    query += ' AND category = ?'
                    params.append(category)
                
                if difficulty:
                    query += ' AND difficulty_level = ?'
                    params.append(difficulty)
                
                query += ' ORDER BY created_at DESC'
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                tasks = []
                columns = [description[0] for description in cursor.description]
                for row in rows:
                    data = dict(zip(columns, row))
                    tasks.append(Task.from_dict(data))
                
                return tasks
        except Exception as e:
            logger.error(f"Error getting available tasks: {e}")
            return []
    
    def get_task(self, task_id: int) -> Optional[Task]:
        """Get task by ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
                row = cursor.fetchone()
                
                if row:
                    columns = [description[0] for description in cursor.description]
                    data = dict(zip(columns, row))
                    return Task.from_dict(data)
                return None
        except Exception as e:
            logger.error(f"Error getting task: {e}")
            return None
