"""
Security Monitoring module
Monitors and manages security events, threats, and system anomalies
"""

import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from enum import Enum
from utils import LoggerFactory, log_execution

logger = LoggerFactory.get_logger(__name__)


class SeverityLevel(Enum):
    """Severity levels for security events"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EventStatus(Enum):
    """Status of security events"""
    OPEN = "open"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"
    FALSE_POSITIVE = "false_positive"


class SecurityMonitor:
    """Manages security monitoring and threat detection"""
    
    def __init__(self):
        """Initialize security monitor"""
        self.logger = logger
        self.threat_signatures = self._initialize_threat_signatures()
    
    @staticmethod
    def _initialize_threat_signatures() -> Dict:
        """Initialize threat signatures for detection
        
        Returns:
            Dict: Threat signatures and patterns
        """
        return {
            'brute_force': {
                'description': 'Multiple failed login attempts',
                'threshold': 5,
                'time_window': 300  # seconds
            },
            'sql_injection': {
                'description': 'Potential SQL injection detected',
                'patterns': ["'", '"', "--", "/*", "*/", "xp_", "sp_"]
            },
            'privilege_escalation': {
                'description': 'Suspicious privilege escalation attempt',
                'indicators': ['admin', 'root', 'sudo']
            },
            'data_exfiltration': {
                'description': 'Unusual data transfer detected',
                'threshold': 1000  # MB
            },
            'malware': {
                'description': 'Suspicious file or process detected',
                'file_extensions': ['.exe', '.dll', '.bat']
            }
        }
    
    @log_execution
    def detect_brute_force_attack(self, login_attempts: pd.DataFrame,
                                  user_id: str,
                                  threshold: int = 5,
                                  time_window: int = 300) -> Tuple[bool, Dict]:
        """Detect brute force login attempts
        
        Args:
            login_attempts: DataFrame of login attempts
            user_id: User ID to check
            threshold: Number of attempts to trigger alert
            time_window: Time window in seconds
            
        Returns:
            Tuple: (is_attack, details)
        """
        try:
            user_attempts = login_attempts[login_attempts['user_id'] == user_id]
            
            if len(user_attempts) < threshold:
                return False, {}
            
            # Check if attempts are within time window
            recent_attempts = user_attempts.tail(threshold)
            
            if 'timestamp' in recent_attempts.columns:
                time_span = (
                    pd.to_datetime(recent_attempts['timestamp']).max() -
                    pd.to_datetime(recent_attempts['timestamp']).min()
                ).total_seconds()
                
                if time_span <= time_window:
                    details = {
                        'user_id': user_id,
                        'failed_attempts': threshold,
                        'time_span_seconds': time_span,
                        'severity': SeverityLevel.HIGH.value
                    }
                    self.logger.warning(f"Brute force attack detected for user {user_id}")
                    return True, details
            
            return False, {}
        except Exception as e:
            self.logger.error(f"Error detecting brute force attack: {str(e)}")
            return False, {}
    
    @log_execution
    def detect_sql_injection_attempt(self, user_input: str) -> Tuple[bool, Dict]:
        """Detect potential SQL injection in user input
        
        Args:
            user_input: User input to analyze
            
        Returns:
            Tuple: (is_injection_attempt, details)
        """
        try:
            patterns = self.threat_signatures['sql_injection']['patterns']
            
            detected_patterns = []
            for pattern in patterns:
                if pattern in user_input.lower():
                    detected_patterns.append(pattern)
            
            if detected_patterns:
                details = {
                    'detected_patterns': detected_patterns,
                    'severity': SeverityLevel.HIGH.value,
                    'timestamp': datetime.now().isoformat()
                }
                self.logger.warning(f"SQL injection attempt detected: {detected_patterns}")
                return True, details
            
            return False, {}
        except Exception as e:
            self.logger.error(f"Error detecting SQL injection: {str(e)}")
            return False, {}
    
    @log_execution
    def analyze_access_pattern(self, access_logs: pd.DataFrame,
                               user_id: str) -> Dict:
        """Analyze user access patterns for anomalies
        
        Args:
            access_logs: DataFrame of access logs
            user_id: User ID to analyze
            
        Returns:
            Dict: Analysis results
        """
        try:
            user_logs = access_logs[access_logs['user_id'] == user_id]
            
            if user_logs.empty:
                return {'status': 'no_data'}
            
            analysis = {
                'total_accesses': len(user_logs),
                'unique_resources': user_logs['resource'].nunique() if 'resource' in user_logs else 0,
                'access_times': user_logs['timestamp'].nunique() if 'timestamp' in user_logs else 0,
                'anomaly_score': 0.0
            }
            
            # Check for suspicious patterns
            if analysis['access_times'] > 100:
                analysis['anomaly_score'] += 0.3  # High frequency access
            
            if analysis['unique_resources'] > 50:
                analysis['anomaly_score'] += 0.3  # Many different resources accessed
            
            analysis['risk_level'] = self._calculate_risk_level(analysis['anomaly_score'])
            
            self.logger.info(f"Analyzed access pattern for user {user_id}: {analysis}")
            return analysis
        except Exception as e:
            self.logger.error(f"Error analyzing access pattern: {str(e)}")
            return {}
    
    @log_execution
    def monitor_system_resources(self, system_metrics: Dict) -> Dict:
        """Monitor system resources for anomalies
        
        Args:
            system_metrics: Dictionary of system metrics
            
        Returns:
            Dict: Monitoring results with alerts
        """
        try:
            alerts = []
            
            # Check CPU usage
            if system_metrics.get('cpu_usage', 0) > 90:
                alerts.append({
                    'metric': 'cpu_usage',
                    'value': system_metrics['cpu_usage'],
                    'severity': SeverityLevel.HIGH.value,
                    'message': 'High CPU usage detected'
                })
            
            # Check memory usage
            if system_metrics.get('memory_usage', 0) > 85:
                alerts.append({
                    'metric': 'memory_usage',
                    'value': system_metrics['memory_usage'],
                    'severity': SeverityLevel.MEDIUM.value,
                    'message': 'High memory usage detected'
                })
            
            # Check disk usage
            if system_metrics.get('disk_usage', 0) > 90:
                alerts.append({
                    'metric': 'disk_usage',
                    'value': system_metrics['disk_usage'],
                    'severity': SeverityLevel.MEDIUM.value,
                    'message': 'Disk space running low'
                })
            
            # Check network connections
            if system_metrics.get('open_connections', 0) > 1000:
                alerts.append({
                    'metric': 'open_connections',
                    'value': system_metrics['open_connections'],
                    'severity': SeverityLevel.MEDIUM.value,
                    'message': 'Unusually high number of network connections'
                })
            
            result = {
                'timestamp': datetime.now().isoformat(),
                'alert_count': len(alerts),
                'alerts': alerts,
                'system_health': 'critical' if len([a for a in alerts if a['severity'] == 'critical']) > 0 else 'warning' if alerts else 'healthy'
            }
            
            if alerts:
                self.logger.warning(f"System alerts detected: {len(alerts)} issues")
            
            return result
        except Exception as e:
            self.logger.error(f"Error monitoring system resources: {str(e)}")
            return {}
    
    @log_execution
    def generate_security_report(self, events: pd.DataFrame) -> Dict:
        """Generate comprehensive security report
        
        Args:
            events: DataFrame of security events
            
        Returns:
            Dict: Security report
        """
        try:
            if events.empty:
                return {'report': 'No events to report', 'event_count': 0}
            
            report = {
                'report_timestamp': datetime.now().isoformat(),
                'total_events': len(events),
                'event_breakdown': {},
                'severity_breakdown': {},
                'top_event_types': [],
                'recommendations': []
            }
            
            # Event type breakdown
            if 'event_type' in events.columns:
                event_types = events['event_type'].value_counts().to_dict()
                report['event_breakdown'] = event_types
                report['top_event_types'] = list(event_types.keys())[:5]
            
            # Severity breakdown
            if 'severity' in events.columns:
                severity_counts = events['severity'].value_counts().to_dict()
                report['severity_breakdown'] = severity_counts
            
            # Generate recommendations
            if report['severity_breakdown'].get('critical', 0) > 0:
                report['recommendations'].append('Critical events detected. Immediate action required.')
            
            if report['total_events'] > 100:
                report['recommendations'].append('High event volume. Consider reviewing security policies.')
            
            self.logger.info(f"Generated security report: {report['total_events']} events")
            return report
        except Exception as e:
            self.logger.error(f"Error generating security report: {str(e)}")
            return {}
    
    @staticmethod
    def _calculate_risk_level(anomaly_score: float) -> str:
        """Calculate risk level based on anomaly score
        
        Args:
            anomaly_score: Anomaly score (0-1)
            
        Returns:
            str: Risk level
        """
        if anomaly_score >= 0.7:
            return 'critical'
        elif anomaly_score >= 0.5:
            return 'high'
        elif anomaly_score >= 0.3:
            return 'medium'
        else:
            return 'low'


# Initialize global security monitor instance
security_monitor = SecurityMonitor()
