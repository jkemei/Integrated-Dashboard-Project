"""
Analytics module
Performs data analysis, calculations, and statistical operations on dashboard data
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from utils import LoggerFactory, log_execution, validate_dataframe

logger = LoggerFactory.get_logger(__name__)


class DataAnalytics:
    """Handles all analytics and data analysis operations"""
    
    def __init__(self):
        """Initialize analytics module"""
        self.logger = logger
    
    @log_execution
    def calculate_metrics(self, data: pd.DataFrame) -> Dict[str, float]:
        """Calculate key metrics from data
        
        Args:
            data: Input dataframe
            
        Returns:
            Dict: Dictionary of calculated metrics
        """
        if data.empty:
            self.logger.warning("Empty dataframe provided for metrics calculation")
            return {}
        
        try:
            metrics = {
                'total_records': len(data),
                'mean_value': data.select_dtypes(include=[np.number]).mean().mean(),
                'median_value': data.select_dtypes(include=[np.number]).median().mean(),
                'std_deviation': data.select_dtypes(include=[np.number]).std().mean(),
                'min_value': data.select_dtypes(include=[np.number]).min().min(),
                'max_value': data.select_dtypes(include=[np.number]).max().max(),
            }
            self.logger.info(f"Calculated metrics: {metrics}")
            return metrics
        except Exception as e:
            self.logger.error(f"Error calculating metrics: {str(e)}")
            return {}
    
    @log_execution
    def detect_anomalies(self, data: pd.DataFrame, column: str, 
                        threshold: float = 2.5) -> List[int]:
        """Detect anomalies in data using statistical methods
        
        Args:
            data: Input dataframe
            column: Column to analyze
            threshold: Standard deviation threshold for anomaly detection
            
        Returns:
            List: Indices of anomalous records
        """
        try:
            if column not in data.columns:
                raise ValueError(f"Column '{column}' not found in dataframe")
            
            numeric_data = pd.to_numeric(data[column], errors='coerce')
            mean = numeric_data.mean()
            std = numeric_data.std()
            
            # Z-score based anomaly detection
            z_scores = np.abs((numeric_data - mean) / std)
            anomalies = np.where(z_scores > threshold)[0].tolist()
            
            self.logger.info(f"Detected {len(anomalies)} anomalies in column '{column}'")
            return anomalies
        except Exception as e:
            self.logger.error(f"Error detecting anomalies: {str(e)}")
            return []
    
    @log_execution
    def calculate_time_series_trend(self, data: pd.DataFrame, 
                                   date_column: str, 
                                   value_column: str) -> Dict[str, any]:
        """Calculate trend analysis for time series data
        
        Args:
            data: Input dataframe
            date_column: Column containing dates
            value_column: Column containing values to analyze
            
        Returns:
            Dict: Trend analysis results
        """
        try:
            # Ensure we have required columns
            validate_dataframe(data, [date_column, value_column])
            
            # Sort by date
            sorted_data = data.sort_values(date_column)
            
            # Simple linear trend
            x = np.arange(len(sorted_data))
            y = pd.to_numeric(sorted_data[value_column], errors='coerce')
            
            # Remove NaN values
            mask = ~(np.isnan(x) | np.isnan(y))
            x = x[mask]
            y = y[mask]
            
            if len(x) < 2:
                return {'trend': 'insufficient_data'}
            
            coefficients = np.polyfit(x, y, 1)
            slope = coefficients[0]
            
            trend = {
                'slope': slope,
                'direction': 'upward' if slope > 0 else 'downward' if slope < 0 else 'stable',
                'coefficient_of_determination': np.corrcoef(x, y)[0, 1]
            }
            
            self.logger.info(f"Calculated trend: {trend}")
            return trend
        except Exception as e:
            self.logger.error(f"Error calculating time series trend: {str(e)}")
            return {}
    
    @log_execution
    def group_and_aggregate(self, data: pd.DataFrame, 
                           group_by: str, 
                           agg_column: str,
                           agg_func: str = 'sum') -> pd.DataFrame:
        """Group data and apply aggregation
        
        Args:
            data: Input dataframe
            group_by: Column to group by
            agg_column: Column to aggregate
            agg_func: Aggregation function (sum, mean, count, etc.)
            
        Returns:
            pd.DataFrame: Aggregated data
        """
        try:
            validate_dataframe(data, [group_by, agg_column])
            
            result = data.groupby(group_by)[agg_column].agg(agg_func).reset_index()
            result.columns = [group_by, f'{agg_column}_{agg_func}']
            
            self.logger.info(f"Grouped data by '{group_by}' with {agg_func} aggregation")
            return result
        except Exception as e:
            self.logger.error(f"Error in group and aggregate: {str(e)}")
            return pd.DataFrame()
    
    @log_execution
    def calculate_correlation_matrix(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate correlation matrix for numeric columns
        
        Args:
            data: Input dataframe
            
        Returns:
            pd.DataFrame: Correlation matrix
        """
        try:
            numeric_data = data.select_dtypes(include=[np.number])
            
            if numeric_data.empty:
                self.logger.warning("No numeric columns found for correlation")
                return pd.DataFrame()
            
            correlation = numeric_data.corr()
            self.logger.info("Calculated correlation matrix")
            return correlation
        except Exception as e:
            self.logger.error(f"Error calculating correlation matrix: {str(e)}")
            return pd.DataFrame()
    
    @log_execution
    def get_statistics_by_category(self, data: pd.DataFrame, 
                                  category_column: str,
                                  value_columns: List[str]) -> Dict:
        """Get statistics grouped by category
        
        Args:
            data: Input dataframe
            category_column: Column containing categories
            value_columns: Columns to calculate statistics for
            
        Returns:
            Dict: Statistics by category
        """
        try:
            validate_dataframe(data, [category_column] + value_columns)
            
            statistics = {}
            for category in data[category_column].unique():
                category_data = data[data[category_column] == category]
                
                stats = {}
                for col in value_columns:
                    numeric_col = pd.to_numeric(category_data[col], errors='coerce')
                    stats[col] = {
                        'mean': numeric_col.mean(),
                        'median': numeric_col.median(),
                        'std': numeric_col.std(),
                        'count': numeric_col.count()
                    }
                
                statistics[str(category)] = stats
            
            self.logger.info(f"Calculated statistics for {len(statistics)} categories")
            return statistics
        except Exception as e:
            self.logger.error(f"Error calculating category statistics: {str(e)}")
            return {}


# Initialize global analytics instance
analytics = DataAnalytics()
