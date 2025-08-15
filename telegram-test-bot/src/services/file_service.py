import os
import aiofiles
from typing import List, Optional, Tuple
from datetime import datetime
from loguru import logger

from config.settings import settings

class FileService:
    """Service for handling file operations."""
    
    def __init__(self, upload_dir: str = "data/uploads"):
        self.upload_dir = upload_dir
        self._ensure_upload_directory()
    
    def _ensure_upload_directory(self):
        """Ensure the upload directory exists."""
        os.makedirs(self.upload_dir, exist_ok=True)
        logger.info(f"Upload directory ensured: {self.upload_dir}")
    
    def _get_candidate_upload_dir(self, candidate_id: int) -> str:
        """Get the upload directory for a specific candidate."""
        candidate_dir = os.path.join(self.upload_dir, str(candidate_id))
        os.makedirs(candidate_dir, exist_ok=True)
        return candidate_dir
    
    def is_file_type_allowed(self, file_name: str) -> bool:
        """Check if the file type is allowed."""
        if not file_name:
            return False
        
        file_extension = file_name.lower().split('.')[-1]
        return file_extension in settings.ALLOWED_FILE_TYPES
    
    def is_file_size_allowed(self, file_size: int) -> bool:
        """Check if the file size is within allowed limits."""
        return file_size <= settings.MAX_FILE_SIZE
    
    def get_file_size_mb(self, file_size_bytes: int) -> float:
        """Convert file size from bytes to MB."""
        return round(file_size_bytes / (1024 * 1024), 2)
    
    async def save_file(self, file_data: bytes, file_name: str, candidate_id: int) -> Optional[str]:
        """Save uploaded file to the candidate's directory."""
        try:
            # Validate file type
            if not self.is_file_type_allowed(file_name):
                logger.warning(f"File type not allowed: {file_name}")
                return None
            
            # Validate file size
            if not self.is_file_size_allowed(len(file_data)):
                logger.warning(f"File size too large: {self.get_file_size_mb(len(file_data))}MB")
                return None
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_name, extension = os.path.splitext(file_name)
            unique_filename = f"{base_name}_{timestamp}{extension}"
            
            # Get candidate upload directory
            candidate_dir = self._get_candidate_upload_dir(candidate_id)
            file_path = os.path.join(candidate_dir, unique_filename)
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(file_data)
            
            logger.info(f"File saved: {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error saving file: {e}")
            return None
    
    def get_file_info(self, file_path: str) -> Optional[dict]:
        """Get information about a saved file."""
        try:
            if not os.path.exists(file_path):
                return None
            
            stat = os.stat(file_path)
            return {
                'path': file_path,
                'name': os.path.basename(file_path),
                'size': stat.st_size,
                'size_mb': self.get_file_size_mb(stat.st_size),
                'created_at': datetime.fromtimestamp(stat.st_ctime),
                'modified_at': datetime.fromtimestamp(stat.st_mtime)
            }
        except Exception as e:
            logger.error(f"Error getting file info: {e}")
            return None
    
    def delete_file(self, file_path: str) -> bool:
        """Delete a file from the upload directory."""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"File deleted: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting file: {e}")
            return False
    
    def get_candidate_files(self, candidate_id: int) -> List[dict]:
        """Get all files uploaded by a candidate."""
        try:
            candidate_dir = self._get_candidate_upload_dir(candidate_id)
            files = []
            
            if os.path.exists(candidate_dir):
                for filename in os.listdir(candidate_dir):
                    file_path = os.path.join(candidate_dir, filename)
                    if os.path.isfile(file_path):
                        file_info = self.get_file_info(file_path)
                        if file_info:
                            files.append(file_info)
            
            return sorted(files, key=lambda x: x['created_at'], reverse=True)
        except Exception as e:
            logger.error(f"Error getting candidate files: {e}")
            return []
    
    def cleanup_old_files(self, days_old: int = 30) -> int:
        """Clean up files older than specified days."""
        try:
            import time
            current_time = time.time()
            cutoff_time = current_time - (days_old * 24 * 60 * 60)
            deleted_count = 0
            
            for root, dirs, files in os.walk(self.upload_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    if os.path.getmtime(file_path) < cutoff_time:
                        if self.delete_file(file_path):
                            deleted_count += 1
            
            logger.info(f"Cleaned up {deleted_count} old files")
            return deleted_count
        except Exception as e:
            logger.error(f"Error cleaning up old files: {e}")
            return 0
    
    def get_storage_stats(self) -> dict:
        """Get storage statistics."""
        try:
            total_size = 0
            total_files = 0
            candidate_count = 0
            
            for root, dirs, files in os.walk(self.upload_dir):
                if root == self.upload_dir:
                    candidate_count = len(dirs)
                else:
                    for file in files:
                        file_path = os.path.join(root, file)
                        if os.path.isfile(file_path):
                            total_size += os.path.getsize(file_path)
                            total_files += 1
            
            return {
                'total_size_bytes': total_size,
                'total_size_mb': self.get_file_size_mb(total_size),
                'total_files': total_files,
                'candidate_count': candidate_count,
                'upload_dir': self.upload_dir
            }
        except Exception as e:
            logger.error(f"Error getting storage stats: {e}")
            return {}
