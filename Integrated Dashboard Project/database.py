"""
Database management module
Handles SQLite database operations, connections, and data persistence
"""

import sqlite3
import pandas as pd
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
from utils import LoggerFactory, log_execution

logger = LoggerFactory.get_logger(__name__)

DB_PATH = "database/dashboard.db"


class DatabaseManager:
    """Manages SQLite database operations"""
    
    def __init__(self, db_path: str = DB_PATH):
        """Initialize database manager
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._initialize_db()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections
        
        Yields:
            sqlite3.Connection: Database connection
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {str(e)}")
            raise
        finally:
            conn.close()
    
    @log_execution
    def _initialize_db(self):
        """Initialize database with required tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Analytics data table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analytics_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    metric_name TEXT NOT NULL,
                    metric_value REAL,
                    category TEXT,
                    source TEXT,
                    UNIQUE(timestamp, metric_name, category)
                )
            ''')
            
            # Security events table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS security_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    event_type TEXT NOT NULL,
                    severity TEXT,
                    description TEXT,
                    source_ip TEXT,
                    status TEXT DEFAULT 'open',
                    resolved_at DATETIME
                )
            ''')
            
            # System logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    log_level TEXT,
                    component TEXT,
                    message TEXT,
                    error_details TEXT
                )
            ''')
            
            # User activities table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_activities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    user_id TEXT,
                    action TEXT,
                    resource TEXT,
                    status TEXT
                )
            ''')
            
            conn.commit()
            logger.info("Database initialized successfully")
    
    @log_execution
    def insert_analytics_data(self, metric_name: str, metric_value: float, 
                             category: str = None, source: str = None) -> bool:
        """Insert analytics data into database
        
        Args:
            metric_name: Name of the metric
            metric_value: Numeric value of the metric
            category: Category of the metric
            source: Source of the data
            
        Returns:
            bool: Success status
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO analytics_data 
                    (metric_name, metric_value, category, source)
                    VALUES (?, ?, ?, ?)
                ''', (metric_name, metric_value, category, source))
                logger.info(f"Inserted analytics data: {metric_name} = {metric_value}")
                return True
        except Exception as e:
            logger.error(f"Error inserting analytics data: {str(e)}")
            return False
    
    @log_execution
    def insert_security_event(self, event_type: str, severity: str, 
                             description: str, source_ip: str = None) -> bool:
        """Insert security event into database
        
        Args:
            event_type: Type of security event
            severity: Severity level (low, medium, high, critical)
            description: Event description
            source_ip: IP address of event source
            
        Returns:
            bool: Success status
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO security_events 
                    (event_type, severity, description, source_ip)
                    VALUES (?, ?, ?, ?)
                ''', (event_type, severity, description, source_ip))
                logger.warning(f"Security event recorded: {event_type} ({severity})")
                return True
        except Exception as e:
            logger.error(f"Error inserting security event: {str(e)}")
            return False
    
    @log_execution
    def get_analytics_data(self, limit: int = 1000) -> pd.DataFrame:
        """Retrieve analytics data from database
        
        Args:
            limit: Maximum number of records to retrieve
            
        Returns:
            pd.DataFrame: Analytics data
        """
        try:
            with self.get_connection() as conn:
                query = f'SELECT * FROM analytics_data ORDER BY timestamp DESC LIMIT {limit}'
                return pd.read_sql_query(query, conn)
        except Exception as e:
            logger.error(f"Error retrieving analytics data: {str(e)}")
            return pd.DataFrame()
    
    @log_execution
    def get_security_events(self, limit: int = 500) -> pd.DataFrame:
        """Retrieve security events from database
        
        Args:
            limit: Maximum number of records to retrieve
            
        Returns:
            pd.DataFrame: Security events
        """
        try:
            with self.get_connection() as conn:
                query = f'SELECT * FROM security_events ORDER BY timestamp DESC LIMIT {limit}'
                return pd.read_sql_query(query, conn)
        except Exception as e:
            logger.error(f"Error retrieving security events: {str(e)}")
            return pd.DataFrame()
    
    @log_execution
    def update_security_event_status(self, event_id: int, status: str) -> bool:
        """Update status of a security event
        
        Args:
            event_id: Event ID to update
            status: New status (open, investigating, resolved)
            
        Returns:
            bool: Success status
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE security_events 
                    SET status = ? 
                    WHERE id = ?
                ''', (status, event_id))
                logger.info(f"Updated security event {event_id} status to {status}")
                return True
        except Exception as e:
            logger.error(f"Error updating security event: {str(e)}")
            return False
    
    @log_execution
    def get_summary_statistics(self) -> Dict[str, Any]:
        """Get summary statistics from database
        
        Returns:
            Dict: Summary statistics
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Total records
                cursor.execute('SELECT COUNT(*) as count FROM analytics_data')
                analytics_count = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) as count FROM security_events')
                security_count = cursor.fetchone()[0]
                
                # Critical events
                cursor.execute('''
                    SELECT COUNT(*) as count FROM security_events 
                    WHERE severity = 'critical' AND status = 'open'
                ''')
                critical_events = cursor.fetchone()[0]
                
                return {
                    'total_analytics': analytics_count,
                    'total_security_events': security_count,
                    'open_critical_events': critical_events
                }
        except Exception as e:
            logger.error(f"Error getting summary statistics: {str(e)}")
            return {}


# Initialize global database manager
db_manager = DatabaseManager()
