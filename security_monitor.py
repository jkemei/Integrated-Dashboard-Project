"""Security monitoring helpers

Provides simple, reusable detection logic for failed login spikes, suspicious
IP identification, abnormal login hours, repeated failed attempts, alert
generation and a basic risk scoring system.

Designed to operate on pandas DataFrames (e.g. loaded from data/security_logs.csv)
and return DataFrames/dicts suitable for Streamlit visualization.
"""
from typing import Optional, Dict, Any, List
import pandas as pd
import numpy as np
import datetime as dt


def load_security_logs(source: Optional[str] = None, df: Optional[pd.DataFrame] = None,
                       timestamp_cols: Optional[List[str]] = None) -> pd.DataFrame:
    """Load security logs from CSV or accept an existing DataFrame.

    Ensures `timestamp` column exists and is parsed as datetime.
    """
    if timestamp_cols is None:
        timestamp_cols = ["timestamp", "time", "date"]

    if df is None and source is None:
        raise ValueError("Either 'source' or 'df' must be provided")

    try:
        if df is None:
            df = pd.read_csv(source, low_memory=False)
        else:
            df = df.copy()

        # Parse timestamp
        ts_col = None
        for c in timestamp_cols:
            if c in df.columns:
                ts_col = c
                break
        if ts_col is None:
            raise KeyError("No timestamp column found in security logs")

        df['timestamp'] = pd.to_datetime(df[ts_col], errors='coerce')
        df = df.sort_values('timestamp').reset_index(drop=True)

        # Normalize common fields
        if 'login_status' not in df.columns and 'event_type' in df.columns:
            # infer login_status from event_type
            df['login_status'] = df['event_type'].apply(lambda x: 'failure' if str(x).lower() in ('auth_failure','brute_force_attempt') else 'success')

        # Ensure failed_attempts numeric
        if 'failed_attempts' in df.columns:
            df['failed_attempts'] = pd.to_numeric(df['failed_attempts'], errors='coerce').fillna(0).astype(int)
        else:
            df['failed_attempts'] = 0

        return df
    except FileNotFoundError:
        raise
    except Exception as e:
        raise RuntimeError(f"Failed to load security logs: {e}")


def detect_failed_login_spikes(df: pd.DataFrame, window: str = '1H', threshold_multiplier: float = 3.0) -> pd.DataFrame:
    """Detect time windows with spikes in failed login counts.

    Returns a DataFrame indexed by window start with columns: failed_count, mean, std, is_spike
    """
    if df.empty:
        return pd.DataFrame()

    try:
        failures = df[df['login_status'].astype(str).str.lower() == 'failure'].copy()
        if failures.empty:
            return pd.DataFrame()

        failures = failures.set_index('timestamp')
        counts = failures['login_status'].resample(window).count().rename('failed_count')

        # rolling baseline over previous 24 windows
        rolling_mean = counts.rolling(window=24, min_periods=1).mean().rename('mean')
        rolling_std = counts.rolling(window=24, min_periods=1).std().fillna(0).rename('std')

        summary = pd.concat([counts, rolling_mean, rolling_std], axis=1).fillna(0)
        summary['is_spike'] = summary['failed_count'] > (summary['mean'] + threshold_multiplier * summary['std'])
        summary = summary.reset_index().rename(columns={'timestamp': 'window_start'})
        return summary
    except Exception as e:
        raise RuntimeError(f"Failed to detect login spikes: {e}")


def identify_suspicious_ips(df: pd.DataFrame, failed_threshold: int = 10, distinct_users_threshold: int = 3) -> pd.DataFrame:
    """Identify IPs that show suspicious behavior.

    Flags IPs with many failures and IPs used by many distinct users.
    Returns DataFrame with ip, failures, distinct_users, suspicious(bool)
    """
    if df.empty:
        return pd.DataFrame()

    try:
        grp = df.groupby('ip_address').agg(
            failures=('login_status', lambda s: (s.astype(str).str.lower() == 'failure').sum()),
            total_events=('login_status', 'count'),
            distinct_users=('user', lambda s: s.dropna().nunique())
        ).reset_index()

        grp['suspicious'] = (grp['failures'] >= failed_threshold) | (grp['distinct_users'] >= distinct_users_threshold)
        grp = grp.sort_values(['failures', 'distinct_users'], ascending=False)
        return grp
    except Exception as e:
        raise RuntimeError(f"Failed to identify suspicious IPs: {e}")


def detect_abnormal_login_hours(df: pd.DataFrame, night_start: int = 0, night_end: int = 6, threshold_pct: float = 0.3) -> pd.DataFrame:
    """Detect users or IPs with an unusual fraction of logins during night hours.

    Returns DataFrame of subjects (user or ip) and pct_night, flagging those above threshold_pct.
    """
    if df.empty:
        return pd.DataFrame()

    try:
        df = df.copy()
        df['hour'] = df['timestamp'].dt.hour
        df['is_night'] = df['hour'].apply(lambda h: 1 if (night_start <= h < 24 and h >= night_start) or (0 <= h < night_end) else 0)

        # by user
        by_user = df.groupby('user').agg(total=('timestamp', 'count'), night=('is_night', 'sum')).reset_index()
        by_user['pct_night'] = by_user['night'] / by_user['total']
        by_user['abnormal'] = by_user['pct_night'] >= threshold_pct

        # by ip
        by_ip = df.groupby('ip_address').agg(total=('timestamp', 'count'), night=('is_night', 'sum')).reset_index()
        by_ip['pct_night'] = by_ip['night'] / by_ip['total']
        by_ip['abnormal'] = by_ip['pct_night'] >= threshold_pct

        return {'by_user': by_user.sort_values('pct_night', ascending=False), 'by_ip': by_ip.sort_values('pct_night', ascending=False)}
    except Exception as e:
        raise RuntimeError(f"Failed to detect abnormal login hours: {e}")


def identify_repeated_failed_attempts(df: pd.DataFrame, window_minutes: int = 30, attempt_threshold: int = 5) -> pd.DataFrame:
    """Identify users or IPs with repeated failed attempts within a short window.

    Returns DataFrame of candidate sequences with start_time, end_time, subject (user/ip), attempts, ip, user
    """
    if df.empty:
        return pd.DataFrame()

    try:
        failures = df[df['login_status'].astype(str).str.lower() == 'failure'].copy()
        if failures.empty:
            return pd.DataFrame()

        results = []
        window = pd.Timedelta(minutes=window_minutes)

        # check per user
        for subject_col in ('user', 'ip_address'):
            grouped = failures.groupby(subject_col)
            for subject, g in grouped:
                times = g['timestamp'].sort_values().reset_index(drop=True)
                if len(times) < attempt_threshold:
                    continue
                # sliding window count
                i = 0
                j = 0
                n = len(times)
                while i < n:
                    while j < n and (times.iloc[j] - times.iloc[i]) <= window:
                        j += 1
                    count = j - i
                    if count >= attempt_threshold:
                        results.append({
                            'subject_type': subject_col,
                            'subject': subject,
                            'start_time': times.iloc[i],
                            'end_time': times.iloc[j-1],
                            'attempts': int(count)
                        })
                    i += 1

        return pd.DataFrame(results).drop_duplicates().sort_values('attempts', ascending=False)
    except Exception as e:
        raise RuntimeError(f"Failed to identify repeated failed attempts: {e}")


def compute_risk_score(ip_row: Dict[str, Any], spike_flag: bool = False, abnormal_hours: bool = False) -> float:
    """Compute a simple risk score (0-100) for an IP or user.

    ip_row should include keys: failures, distinct_users, total_events
    We use weighted heuristics.
    """
    try:
        failures = int(ip_row.get('failures', 0))
        distinct = int(ip_row.get('distinct_users', 0))
        total = int(ip_row.get('total_events', 0)) if ip_row.get('total_events', 0) else 1

        score = 0.0
        # failures weight
        score += min(50, failures * 2)
        # distinct users weight
        score += min(20, distinct * 5)
        # event density
        density = failures / total
        score += min(20, density * 100)
        # spike and abnormal hours bonuses
        if spike_flag:
            score += 15
        if abnormal_hours:
            score += 10

        return float(min(100.0, score))
    except Exception:
        return 0.0


def generate_alerts(df: pd.DataFrame,
                    spike_window: str = '1H',
                    failure_threshold: int = 10,
                    repeated_window_minutes: int = 30,
                    repeated_attempts: int = 5) -> pd.DataFrame:
    """Generate alert rows combining multiple detectors and risk scoring.

    Returns DataFrame with timestamp, alert_type, ip_address, user, score, message, details
    """
    if df.empty:
        return pd.DataFrame()

    try:
        alerts = []

        # spike detection
        spikes = detect_failed_login_spikes(df, window=spike_window)
        spike_windows = spikes[spikes['is_spike']]

        for _, row in spike_windows.iterrows():
            alerts.append({
                'timestamp': row['window_start'],
                'alert_type': 'failed_login_spike',
                'ip_address': None,
                'user': None,
                'score': 50 + min(50, int(row['failed_count'])),
                'message': f"Spike of {int(row['failed_count'])} failed logins in window",
                'details': row.to_dict()
            })

        # suspicious IPs
        suspicious = identify_suspicious_ips(df, failed_threshold=failure_threshold)
        for _, r in suspicious[suspicious['suspicious']].iterrows():
            ip = r['ip_address']
            # check abnormal hours for this ip
            ab = detect_abnormal_login_hours(df[df['ip_address'] == ip])
            ip_abnormal = False
            if isinstance(ab, dict):
                ip_abnormal = not ab['by_ip'].empty and ab['by_ip'].iloc[0]['abnormal']

            score = compute_risk_score(r.to_dict(), spike_flag=False, abnormal_hours=ip_abnormal)
            alerts.append({
                'timestamp': df['timestamp'].max(),
                'alert_type': 'suspicious_ip',
                'ip_address': ip,
                'user': None,
                'score': score,
                'message': f"Suspicious IP {ip}: {int(r['failures'])} failures, {int(r['distinct_users'])} users",
                'details': r.to_dict()
            })

        # repeated failed attempts sequences
        repeats = identify_repeated_failed_attempts(df, window_minutes=repeated_window_minutes, attempt_threshold=repeated_attempts)
        for _, s in repeats.iterrows():
            alerts.append({
                'timestamp': s['start_time'],
                'alert_type': 'repeated_failed_attempts',
                'ip_address': s['subject'] if s['subject_type'] == 'ip_address' else None,
                'user': s['subject'] if s['subject_type'] == 'user' else None,
                'score': min(100.0, 20 + s['attempts'] * 5),
                'message': f"{int(s['attempts'])} failed attempts for {s['subject']} between {s['start_time']} and {s['end_time']}",
                'details': s.to_dict()
            })

        alerts_df = pd.DataFrame(alerts)
        if not alerts_df.empty:
            alerts_df = alerts_df.sort_values('score', ascending=False).reset_index(drop=True)

        return alerts_df
    except Exception as e:
        raise RuntimeError(f"Failed to generate alerts: {e}")


def prepare_streamlit_outputs(df: pd.DataFrame) -> Dict[str, Any]:
    """Run detectors and return a dict of DataFrames/results suitable for dashboards.

    Keys: spikes, suspicious_ips, abnormal_hours, repeats, alerts
    """
    try:
        logs = load_security_logs(df=df)
        spikes = detect_failed_login_spikes(logs)
        suspicious = identify_suspicious_ips(logs)
        abnormal = detect_abnormal_login_hours(logs)
        repeats = identify_repeated_failed_attempts(logs)
        alerts = generate_alerts(logs)

        return {
            'logs': logs,
            'spikes': spikes,
            'suspicious_ips': suspicious,
            'abnormal_hours': abnormal,
            'repeats': repeats,
            'alerts': alerts
        }
    except Exception as e:
        raise RuntimeError(f"Failed to prepare streamlit outputs: {e}")


if __name__ == '__main__':
    # quick smoke run when executed directly
    try:
        df = load_security_logs(source='data/security_logs.csv')
        out = prepare_streamlit_outputs(df)
        print('Spikes rows:', len(out['spikes']) if not out['spikes'].empty else 0)
        print('Suspicious IPs:', len(out['suspicious_ips']))
        print('Alerts generated:', len(out['alerts']))
    except Exception as e:
        print('Smoke test failed:', e)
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
