"""Business analytics helpers

Provides functions to compute revenue KPIs, trends, top products,
regional performance and simple customer segmentation.

Designed to return pandas DataFrames and simple dicts suitable for
use with Streamlit (`st.dataframe`) and Plotly (DataFrame or dict inputs).
"""
from typing import Optional, Tuple, Dict, Any

import pandas as pd
import numpy as np


def load_sales_data(source: Optional[str] = None, df: Optional[pd.DataFrame] = None,
                    date_cols: Optional[list] = None) -> pd.DataFrame:
    """Load sales data from a CSV path or accept an existing DataFrame.

    Args:
        source: Path to CSV file (if provided)
        df: Existing DataFrame (if provided)
        date_cols: List of columns to try to parse as dates (default ['date','timestamp'])

    Returns:
        pd.DataFrame: cleaned DataFrame with parsed dates and numeric revenue/quantity
    """
    if date_cols is None:
        date_cols = ["date", "timestamp"]

    if df is None and source is None:
        raise ValueError("Either 'source' or 'df' must be provided")

    try:
        if df is None:
            df = pd.read_csv(source, low_memory=False)
        else:
            df = df.copy()

        # parse date column
        for col in date_cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')

        # ensure revenue and quantity columns exist and are numeric
        if 'revenue' in df.columns:
            df['revenue'] = (
                df['revenue'].astype(str)
                .str.replace(r'[^0-9.\-]', '', regex=True)
                .replace('', '0')
                .astype(float)
            )
        if 'quantity' in df.columns:
            df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(0).astype(int)

        return df
    except FileNotFoundError:
        raise
    except Exception as e:
        raise RuntimeError(f"Failed to load sales data: {e}")


def total_revenue(df: pd.DataFrame) -> float:
    """Return total revenue (sum of `revenue` column).

    Args:
        df: Sales DataFrame

    Returns:
        float: total revenue
    """
    try:
        if 'revenue' not in df.columns:
            raise KeyError("'revenue' column not found in DataFrame")
        return float(df['revenue'].sum())
    except Exception:
        return 0.0


def monthly_sales_trends(df: pd.DataFrame, date_col: str = 'date') -> pd.DataFrame:
    """Aggregate monthly revenue and quantity trends.

    Returns a DataFrame with columns: `period` (YYYY-MM), `revenue`, `quantity`, `revenue_pct_change`.
    """
    if date_col not in df.columns:
        raise KeyError(f"Date column '{date_col}' not found")

    tmp = df.dropna(subset=[date_col]).copy()
    tmp['period'] = tmp[date_col].dt.to_period('M').astype(str)

    grouped = tmp.groupby('period').agg(revenue=('revenue', 'sum'), quantity=('quantity', 'sum')).reset_index()
    grouped['revenue_pct_change'] = grouped['revenue'].pct_change().fillna(0)
    return grouped


def top_products(df: pd.DataFrame, by: str = 'revenue', n: int = 10) -> pd.DataFrame:
    """Return top `n` products by `by` metric (revenue or quantity).
    """
    if 'product' not in df.columns:
        raise KeyError("'product' column not found in DataFrame")
    if by not in ('revenue', 'quantity'):
        raise ValueError("'by' must be 'revenue' or 'quantity'")

    agg = df.groupby('product').agg(revenue=('revenue', 'sum'), quantity=('quantity', 'sum'))
    agg = agg.sort_values(by=by, ascending=False).reset_index()
    return agg.head(n)


def regional_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate revenue and quantity by region and compute average order value.
    """
    if 'region' not in df.columns:
        raise KeyError("'region' column not found in DataFrame")

    agg = df.groupby('region').agg(total_revenue=('revenue', 'sum'),
                                   total_quantity=('quantity', 'sum'),
                                   orders=('transaction_id', 'count'))
    agg['avg_order_value'] = (agg['total_revenue'] / agg['orders']).fillna(0)
    agg = agg.reset_index().sort_values('total_revenue', ascending=False)
    return agg


def customer_segmentation(df: pd.DataFrame) -> pd.DataFrame:
    """Simple segmentation by `customer_type`.

    Returns aggregated metrics per customer_type useful for dashboards.
    """
    if 'customer_type' not in df.columns:
        raise KeyError("'customer_type' column not found in DataFrame")

    seg = df.groupby('customer_type').agg(total_revenue=('revenue', 'sum'),
                                          orders=('transaction_id', 'count'),
                                          avg_order_value=('revenue', lambda x: x.sum() / max(1, x.count())))
    seg['revenue_share'] = seg['total_revenue'] / seg['total_revenue'].sum()
    return seg.reset_index().sort_values('total_revenue', ascending=False)


def kpi_calculations(df: pd.DataFrame, date_col: str = 'date') -> Dict[str, Any]:
    """Compute key KPIs: total revenue, total orders, AOV, avg quantity, MoM growth.

    Returns a dictionary of KPI values and small DataFrames for trends where appropriate.
    """
    if 'revenue' not in df.columns:
        raise KeyError("'revenue' column not found in DataFrame")

    total_rev = float(df['revenue'].sum())
    total_orders = int(df['transaction_id'].nunique()) if 'transaction_id' in df.columns else int(len(df))
    aov = total_rev / max(1, total_orders)
    avg_quantity = float(df['quantity'].mean()) if 'quantity' in df.columns else 0.0

    # Monthly trends for growth
    try:
        trends = monthly_sales_trends(df, date_col=date_col)
        if len(trends) >= 2:
            latest = trends.iloc[-1]['revenue']
            prev = trends.iloc[-2]['revenue']
            mom_growth = (latest - prev) / prev if prev != 0 else np.nan
        else:
            mom_growth = np.nan
    except Exception:
        trends = pd.DataFrame()
        mom_growth = np.nan

    return {
        'total_revenue': total_rev,
        'total_orders': total_orders,
        'average_order_value': aov,
        'average_quantity': avg_quantity,
        'month_over_month_growth': mom_growth,
        'monthly_trends': trends
    }


def to_streamlit(df: pd.DataFrame) -> pd.DataFrame:
    """Return DataFrame directly for Streamlit `st.dataframe` use.

    Included for explicitness in dashboard code.
    """
    return df


def prepare_plotly_series(df: pd.DataFrame, x_col: str, y_col: str) -> Dict[str, Any]:
    """Return a lightweight dict of x/y series for Plotly plotting.

    This avoids forcing plotly as a hard dependency; Streamlit+Plotly can accept these directly.
    """
    if x_col not in df.columns or y_col not in df.columns:
        raise KeyError("Requested columns not in DataFrame")
    return {"x": df[x_col].tolist(), "y": df[y_col].tolist(), "name": f"{y_col} by {x_col}"}


if __name__ == '__main__':
    # quick manual smoke test when executed directly
    try:
        df = load_sales_data(source='data/business_data.csv')
        print('Total revenue:', total_revenue(df))
        print('Top products:\n', top_products(df).head())
    except Exception as e:
        print('Smoke test failed:', e)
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
