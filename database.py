"""
Database management module
Handles SQLite database operations, connections, and data persistence
"""

import os
import sqlite3
import pandas as pd
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
from utils import LoggerFactory, log_execution

# SQLAlchemy for higher-level DB operations
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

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
        self._engine: Optional[Engine] = None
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

    def get_sqlalchemy_engine(self) -> Engine:
        """Create or return a cached SQLAlchemy engine for the SQLite database.

        Returns:
            Engine: SQLAlchemy engine instance
        """
        if self._engine is None:
            try:
                # Ensure directory exists
                db_dir = os.path.dirname(self.db_path)
                if db_dir and not os.path.exists(db_dir):
                    os.makedirs(db_dir, exist_ok=True)

                engine_url = f"sqlite:///{self.db_path}"
                self._engine = create_engine(engine_url, connect_args={"check_same_thread": False})
                logger.info("SQLAlchemy engine created")
            except SQLAlchemyError as e:
                logger.error(f"Failed to create SQLAlchemy engine: {e}")
                raise
        return self._engine

    @log_execution
    def list_tables(self) -> List[str]:
        """List tables in the connected database using SQLAlchemy inspector.

        Returns:
            List[str]: Table names
        """
        try:
            engine = self.get_sqlalchemy_engine()
            inspector = inspect(engine)
            return inspector.get_table_names()
        except Exception as e:
            logger.error(f"Error listing tables: {e}")
            return []
    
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

    @log_execution
    def load_csv_to_table(self, csv_path: str, table_name: Optional[str] = None,
                          if_exists: str = 'append', index: bool = False,
                          chunksize: Optional[int] = None) -> bool:
        """Load a CSV file into a database table using pandas + SQLAlchemy.

        Args:
            csv_path: Path to the CSV file
            table_name: Target table name. If None, derived from filename
            if_exists: 'fail', 'replace', or 'append'
            index: Whether to write DataFrame index as a column
            chunksize: If set, read CSV in chunks of this many rows

        Returns:
            bool: Success status
        """
        try:
            if table_name is None:
                table_name = os.path.splitext(os.path.basename(csv_path))[0]

            engine = self.get_sqlalchemy_engine()

            if chunksize and chunksize > 0:
                for chunk in pd.read_csv(csv_path, chunksize=chunksize):
                    chunk.to_sql(name=table_name, con=engine, if_exists=if_exists, index=index, method='multi')
                    # after first chunk, switch to append
                    if_exists = 'append'
            else:
                df = pd.read_csv(csv_path)
                df.to_sql(name=table_name, con=engine, if_exists=if_exists, index=index, method='multi')

            logger.info(f"Loaded CSV '{csv_path}' into table '{table_name}'")
            return True
        except (SQLAlchemyError, pd.errors.EmptyDataError, FileNotFoundError) as e:
            logger.error(f"Failed to load CSV to table: {e}")
            return False

    @log_execution
    def insert_dataframe(self, df: pd.DataFrame, table_name: str,
                         if_exists: str = 'append', index: bool = False) -> bool:
        """Insert a pandas DataFrame into the database.

        Args:
            df: DataFrame to insert
            table_name: Target table name
            if_exists: 'fail', 'replace', or 'append'
            index: Whether to write DataFrame index as a column

        Returns:
            bool: Success status
        """
        try:
            engine = self.get_sqlalchemy_engine()
            df.to_sql(name=table_name, con=engine, if_exists=if_exists, index=index, method='multi')
            logger.info(f"Inserted DataFrame into table '{table_name}' ({len(df)} rows)")
            return True
        except SQLAlchemyError as e:
            logger.error(f"Failed to insert DataFrame: {e}")
            return False

    @log_execution
    def query(self, sql: str, params: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """Run a SQL query and return a pandas DataFrame.

        Args:
            sql: SQL query string
            params: Optional parameters for the query

        Returns:
            pd.DataFrame: Query results
        """
        try:
            engine = self.get_sqlalchemy_engine()
            return pd.read_sql_query(sql, engine, params=params)
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return pd.DataFrame()

    @log_execution
    def read_table(self, table_name: str, limit: Optional[int] = None) -> pd.DataFrame:
        """Read an entire table (or limited rows) into a pandas DataFrame.

        Args:
            table_name: Table name to read
            limit: Optional limit on number of rows

        Returns:
            pd.DataFrame: Table contents
        """
        try:
            engine = self.get_sqlalchemy_engine()
            sql = f"SELECT * FROM {table_name}"
            if limit is not None:
                sql = f"{sql} LIMIT {int(limit)}"
            return pd.read_sql_query(sql, engine)
        except Exception as e:
            logger.error(f"Failed to read table '{table_name}': {e}")
            return pd.DataFrame()

    @log_execution
    def get_table_schema(self, table_name: str) -> Dict[str, Any]:
        """Return a table schema description using SQLAlchemy inspector.

        Args:
            table_name: Table to inspect

        Returns:
            Dict: Keys `columns` (list of dicts) and `primary_key`.
        """
        try:
            engine = self.get_sqlalchemy_engine()
            inspector = inspect(engine)
            cols = inspector.get_columns(table_name)
            pk = inspector.get_pk_constraint(table_name).get('constrained_columns', [])
            return {"columns": cols, "primary_key": pk}
        except Exception as e:
            logger.error(f"Failed to get schema for '{table_name}': {e}")
            return {}

    @log_execution
    def drop_table(self, table_name: str) -> bool:
        """Drop a table if it exists.

        Args:
            table_name: Table to drop

        Returns:
            bool: Success status
        """
        try:
            engine = self.get_sqlalchemy_engine()
            with engine.connect() as conn:
                conn.execute(f"DROP TABLE IF EXISTS {table_name}")
            logger.info(f"Dropped table '{table_name}' (if existed)")
            return True
        except Exception as e:
            logger.error(f"Failed to drop table '{table_name}': {e}")
            return False

    @log_execution
    def execute(self, sql: str, params: Optional[Dict[str, Any]] = None) -> bool:
        """Execute a non-query SQL statement (INSERT/UPDATE/DELETE/etc.).

        Args:
            sql: SQL statement
            params: Optional parameters

        Returns:
            bool: Success status
        """
        try:
            engine = self.get_sqlalchemy_engine()
            with engine.begin() as conn:
                if params:
                    conn.execute(sql, params)
                else:
                    conn.execute(sql)
            return True
        except Exception as e:
            logger.error(f"SQL execution failed: {e}")
            return False


# Initialize global database manager
db_manager = DatabaseManager()
