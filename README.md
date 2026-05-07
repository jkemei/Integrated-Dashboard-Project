<<<<<<< HEAD
# Integrated Data Analytics and Security Monitoring Dashboard

A comprehensive, professional-grade dashboard built with Python, Streamlit, and SQLite for real-time data analytics and security event monitoring.

## 📋 Features

### Core Analytics
- **Data Ingestion**: Import and process data from multiple sources
- **Real-time Analytics**: Calculate metrics, trends, and statistical analysis
- **Anomaly Detection**: Identify outliers and unusual patterns in data
- **Visualization**: Interactive charts and graphs using Plotly
- **Category Analysis**: Group and aggregate data by custom categories

### Security Monitoring
- **Threat Detection**: Brute force, SQL injection, and suspicious activity detection
- **Event Management**: Track, log, and manage security events
- **Risk Assessment**: Analyze user access patterns and system anomalies
- **Alert System**: Real-time alerts for critical security events
- **Comprehensive Reporting**: Generate security reports and insights

### Data Management
- **SQLite Database**: Efficient local data storage
- **Database Management**: Automatic schema creation and data persistence
- **Query Interface**: Retrieve and export data easily
- **Data Validation**: Input sanitization and validation

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or download the project:**
```bash
cd "Integrated Dashboard Final Project"
```

2. **Create a virtual environment (recommended):**
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Initialize the database:**
```bash
python -c "from database import db_manager; print('Database initialized')"
```

### Running the Dashboard

```bash
streamlit run dashboard.py
```

The dashboard will open in your default browser at `http://localhost:8501`

## 📁 Project Structure

```
Integrated Dashboard Final Project/
├── app/                        # Application-specific modules
├── data/                       # Data files and imports
├── database/                   # Database files
│   └── dashboard.db           # SQLite database
├── visuals/                   # Custom visualization modules
├── logs/                      # Application and error logs
├── dashboard.py               # Main Streamlit application
├── analytics.py               # Analytics and data processing
├── security_monitor.py        # Security monitoring and threat detection
├── database.py                # Database management
├── utils.py                   # Utility functions and logging
├── requirements.txt           # Python dependencies
├── README.md                  # This file
└── .gitignore                 # Git ignore rules
```

## 📊 Dashboard Pages

### 1. Overview
- Real-time key metrics
- Analytics trends visualization
- Security event distribution
- Last update timestamp

### 2. Analytics
- Data metrics (mean, median, std deviation)
- Time series analysis
- Value distribution histograms
- Category-based statistics

### 3. Security Monitoring
- Critical security alerts
- Security metrics dashboard
- Event timeline visualization
- Events by type and severity
- Recent events table

### 4. Settings & Configuration
- Database management
- Alert configuration
- System information
- Export options

## 🔧 Core Modules

### `database.py`
Database management and data persistence
- Connection pooling
- Automatic schema initialization
- CRUD operations for analytics and security events

### `analytics.py`
Data analysis and statistical operations
- Metrics calculation
- Anomaly detection
- Time series trend analysis
- Correlation analysis

### `security_monitor.py`
Security event monitoring and threat detection
- Brute force detection
- SQL injection detection
- Access pattern analysis
- System resource monitoring
- Security reporting

### `utils.py`
Utility functions and helpers
- Logging configuration
- Execution tracking
- Input validation and sanitization
- Data formatting

## 💾 Database Schema

### analytics_data
Stores analytical metrics and measurements
- `id`: Primary key
- `timestamp`: Record creation time
- `metric_name`: Name of the metric
- `metric_value`: Numeric value
- `category`: Data category
- `source`: Data source identifier

### security_events
Stores security events and threats
- `id`: Primary key
- `timestamp`: Event time
- `event_type`: Type of security event
- `severity`: Critical, high, medium, low
- `description`: Event details
- `source_ip`: IP address of event source
- `status`: open, investigating, resolved
- `resolved_at`: Resolution timestamp

### system_logs
Stores system and application logs
- `id`: Primary key
- `timestamp`: Log time
- `log_level`: info, warning, error, critical
- `component`: Source component
- `message`: Log message
- `error_details`: Error information

### user_activities
Stores user actions and activities
- `id`: Primary key
- `timestamp`: Activity time
- `user_id`: User identifier
- `action`: Action performed
- `resource`: Resource accessed
- `status`: Action result

## 🔐 Security Features

- **Input Sanitization**: Prevents SQL injection and XSS attacks
- **Logging**: Comprehensive audit trails for all operations
- **Error Handling**: Graceful error handling with detailed logging
- **Data Validation**: Validates all inputs before processing
- **Access Logging**: Tracks all system access and changes

## 📈 Sample Data Integration

To add sample data for testing:

```python
from database import db_manager
from analytics import analytics
import pandas as pd

# Insert analytics data
db_manager.insert_analytics_data(
    metric_name="CPU Usage",
    metric_value=45.2,
    category="system",
    source="monitoring_agent"
)

# Insert security event
db_manager.insert_security_event(
    event_type="login_attempt",
    severity="low",
    description="Failed login attempt",
    source_ip="192.168.1.100"
)
```

## 🛠️ Development

### Adding New Analytics Metrics
Extend the `DataAnalytics` class in `analytics.py`:

```python
@log_execution
def new_analysis_method(self, data: pd.DataFrame) -> Dict:
    """Your new analysis method"""
    # Implementation here
    pass
```

### Adding New Security Checks
Extend the `SecurityMonitor` class in `security_monitor.py`:

```python
@log_execution
def new_threat_detection(self, data: pd.DataFrame) -> Tuple[bool, Dict]:
    """Your new threat detection method"""
    # Implementation here
    pass
```

## 📝 Logging

All application activities are logged to `logs/dashboard.log`. Log levels include:
- INFO: General information
- WARNING: Warning messages
- ERROR: Error messages
- CRITICAL: Critical issues

## 🐛 Troubleshooting

### Database Issues
- Ensure `database/` directory exists
- Check file permissions for `logs/` directory
- Delete `database/dashboard.db` and reinitialize if corrupted

### Streamlit Issues
- Clear Streamlit cache: `streamlit cache clear`
- Check if port 8501 is available
- Try running with: `streamlit run dashboard.py --logger.level=debug`

### Import Errors
- Ensure all packages are installed: `pip install -r requirements.txt`
- Verify virtual environment is activated
- Check Python version (3.8+)

## 📚 Dependencies

- **streamlit**: Web application framework
- **pandas**: Data manipulation and analysis
- **plotly**: Interactive visualizations
- **numpy**: Numerical computing
- **scipy**: Scientific computing
- **scikit-learn**: Machine learning algorithms
- **sqlalchemy**: Database toolkit
- **pydantic**: Data validation
- **requests**: HTTP library
- **python-dotenv**: Environment variable management

## 🤝 Contributing

To contribute to this project:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is provided as-is for educational and professional use.

## 📞 Support

For issues, questions, or suggestions:
1. Check the troubleshooting section
2. Review the logs in `logs/dashboard.log`
3. Ensure all dependencies are installed correctly

## 🎯 Roadmap

Future enhancements planned:
- Machine learning predictions
- Advanced threat intelligence
- Multi-user authentication
- Data export to multiple formats
- Real-time notifications
- Performance optimization
- API integration
- Advanced reporting

## 📅 Version History

### v1.0.0 (Initial Release)
- Core dashboard functionality
- Basic analytics and security monitoring
- SQLite database integration
- Streamlit UI implementation

---

**Last Updated**: May 2024  
**Version**: 1.0.0  
**Status**: Production Ready
=======
# CIDM-6395-Eric-Ocansey
CIDM-6395-Eric Ocansey
>>>>>>> 64d80e8f58570b189f3e27ea21ad6cf9a3797ef9
