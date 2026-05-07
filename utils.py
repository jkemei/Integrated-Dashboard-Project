"""
Utility functions for the Integrated Dashboard
Provides helper functions for logging, data validation, formatting, and common operations
"""

import logging
import os
from datetime import datetime
from functools import wraps
from typing import Any, Callable, List, Dict
import json

# Configure logging
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, 'dashboard.log')),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class LoggerFactory:
    """Factory class for creating loggers"""
    
    @staticmethod
    def get_logger(name: str) -> logging.Logger:
        """Get a logger instance
        
        Args:
            name: Logger name (typically __name__)
            
        Returns:
            logging.Logger: Configured logger instance
        """
        return logging.getLogger(name)


def log_execution(func: Callable) -> Callable:
    """Decorator to log function execution time and results
    
    Args:
        func: Function to decorate
        
    Returns:
        Callable: Decorated function
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        logger_instance = LoggerFactory.get_logger(func.__module__)
        logger_instance.info(f"Executing: {func.__name__}")
        
        start_time = datetime.now()
        try:
            result = func(*args, **kwargs)
            duration = (datetime.now() - start_time).total_seconds()
            logger_instance.info(f"Completed: {func.__name__} (Duration: {duration:.2f}s)")
            return result
        except Exception as e:
            logger_instance.error(f"Error in {func.__name__}: {str(e)}", exc_info=True)
            raise
    
    return wrapper


def validate_dataframe(df, required_columns: List[str]) -> bool:
    """Validate that a dataframe has required columns
    
    Args:
        df: DataFrame to validate
        required_columns: List of required column names
        
    Returns:
        bool: True if valid, raises exception otherwise
    """
    missing_cols = set(required_columns) - set(df.columns)
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")
    return True


def format_timestamp(dt: datetime) -> str:
    """Format datetime to readable string
    
    Args:
        dt: Datetime object
        
    Returns:
        str: Formatted timestamp
    """
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def sanitize_input(user_input: str) -> str:
    """Sanitize user input to prevent SQL injection
    
    Args:
        user_input: Raw user input
        
    Returns:
        str: Sanitized input
    """
    # Remove potentially dangerous characters
    dangerous_chars = ["'", '"', ";", "--", "/*", "*/", "xp_", "sp_"]
    sanitized = user_input
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, "")
    return sanitized.strip()


def parse_json_safe(json_string: str) -> Dict:
    """Safely parse JSON string with error handling
    
    Args:
        json_string: JSON string to parse
        
    Returns:
        Dict: Parsed JSON data
    """
    try:
        return json.loads(json_string)
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing error: {str(e)}")
        return {}


def format_file_size(size_bytes: int) -> str:
    """Format byte size to human-readable format
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        str: Formatted size string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def get_timestamp() -> str:
    """Get current timestamp in ISO format
    
    Returns:
        str: Current timestamp
    """
    return datetime.now().isoformat()
