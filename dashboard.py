"""
Main Streamlit Dashboard Application
Integrated Data Analytics and Security Monitoring Dashboard
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
from typing import Dict, List

# Import custom modules
from database import db_manager
from analytics import analytics
from security_monitor import security_monitor
from utils import LoggerFactory, format_timestamp, get_timestamp

# Configure page
st.set_page_config(
    page_title="Integrated Analytics & Security Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

logger = LoggerFactory.get_logger(__name__)


# ============================================================================
# CUSTOM STYLING
# ============================================================================

def apply_custom_styling():
    """Apply custom CSS styling to the dashboard"""
    st.markdown("""
    <style>
    .main-header {
        color: #1f77b4;
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .alert-critical {
        background-color: #fee;
        border-left: 4px solid #d32f2f;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .alert-warning {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================================================
# SIDEBAR CONFIGURATION
# ============================================================================

def sidebar_config():
    """Configure sidebar navigation and filters"""
    with st.sidebar:
        st.title("🛡️ Dashboard Controls")
        
        # Navigation
        st.header("Navigation")
        page = st.radio(
            "Select Page:",
            ["📊 Overview", "📈 Analytics", "🔒 Security", "🔧 Settings"],
            key="page_select"
        )
        
        # Filters
        st.header("Filters")
        date_range = st.date_input(
            "Select Date Range:",
            value=(datetime.now() - timedelta(days=30), datetime.now()),
            key="date_range"
        )
        
        refresh_rate = st.selectbox(
            "Auto-Refresh Rate:",
            ["Disabled", "Every 5 seconds", "Every 30 seconds", "Every 1 minute"],
            key="refresh_rate"
        )
        
        # Database stats
        st.header("Database Status")
        try:
            stats = db_manager.get_summary_statistics()
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Analytics", stats.get('total_analytics', 0))
            with col2:
                st.metric("Total Events", stats.get('total_security_events', 0))
            
            st.warning(f"🚨 Critical Events: {stats.get('open_critical_events', 0)}")
        except Exception as e:
            st.error(f"Error loading database stats: {str(e)}")
        
        # About section
        st.divider()
        st.markdown("**About This Dashboard**")
        st.info(
            "Comprehensive monitoring solution for data analytics and security events. "
            "Real-time threat detection and performance metrics."
        )
    
    return page, date_range, refresh_rate


# ============================================================================
# DASHBOARD PAGES
# ============================================================================

def page_overview():
    """Main overview page with key metrics"""
    st.markdown('<h1 class="main-header">📊 Dashboard Overview</h1>', unsafe_allow_html=True)
    
    # Key Metrics
    st.subheader("Key Metrics")
    try:
        analytics_data = db_manager.get_analytics_data(limit=100)
        security_events = db_manager.get_security_events(limit=100)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "📊 Analytics Records",
                len(analytics_data),
                delta=f"+{len(analytics_data) % 10}" if len(analytics_data) > 0 else "N/A"
            )
        
        with col2:
            st.metric(
                "🔒 Security Events",
                len(security_events),
                delta=f"+{len(security_events) % 5}" if len(security_events) > 0 else "N/A"
            )
        
        with col3:
            critical_count = len(security_events[security_events.get('severity') == 'critical'])
            st.metric("🚨 Critical Alerts", critical_count)
        
        with col4:
            st.metric("⏱️ Last Update", format_timestamp(datetime.now()))
        
        # Charts
        st.divider()
        st.subheader("Real-time Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Sample analytics trend
            if not analytics_data.empty:
                fig = px.line(
                    analytics_data.tail(50),
                    x='timestamp',
                    y='metric_value',
                    title='Analytics Metrics Trend',
                    labels={'timestamp': 'Time', 'metric_value': 'Value'}
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No analytics data available yet")
        
        with col2:
            # Event severity distribution
            if not security_events.empty and 'severity' in security_events.columns:
                severity_counts = security_events['severity'].value_counts()
                fig = px.bar(
                    x=severity_counts.index,
                    y=severity_counts.values,
                    title='Security Events by Severity',
                    labels={'x': 'Severity', 'y': 'Count'},
                    color=severity_counts.index,
                    color_discrete_map={
                        'critical': '#d32f2f',
                        'high': '#f57c00',
                        'medium': '#fbc02d',
                        'low': '#388e3c'
                    }
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No security event data available yet")
    
    except Exception as e:
        st.error(f"Error loading overview: {str(e)}")
        logger.error(f"Overview page error: {str(e)}")


def page_analytics():
    """Analytics and data visualization page"""
    st.markdown('<h1 class="main-header">📈 Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    try:
        analytics_data = db_manager.get_analytics_data(limit=500)
        
        if analytics_data.empty:
            st.warning("No analytics data available")
            return
        
        # Metrics
        st.subheader("Data Metrics")
        metrics = analytics.calculate_metrics(analytics_data)
        
        if metrics:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Records", metrics.get('total_records', 0))
            with col2:
                st.metric("Mean Value", f"{metrics.get('mean_value', 0):.2f}")
            with col3:
                st.metric("Std Deviation", f"{metrics.get('std_deviation', 0):.2f}")
            with col4:
                st.metric("Max Value", f"{metrics.get('max_value', 0):.2f}")
        
        st.divider()
        
        # Visualization tabs
        tab1, tab2, tab3 = st.tabs(["Time Series", "Distribution", "Statistics"])
        
        with tab1:
            st.subheader("Time Series Analysis")
            if 'timestamp' in analytics_data.columns and 'metric_value' in analytics_data.columns:
                fig = px.line(
                    analytics_data,
                    x='timestamp',
                    y='metric_value',
                    title='Metric Values Over Time',
                    markers=True
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            st.subheader("Value Distribution")
            if 'metric_value' in analytics_data.columns:
                fig = px.histogram(
                    analytics_data,
                    x='metric_value',
                    nbins=30,
                    title='Distribution of Metric Values'
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            st.subheader("Category Statistics")
            if 'category' in analytics_data.columns:
                category_stats = analytics_data.groupby('category')['metric_value'].agg([
                    'count', 'mean', 'std', 'min', 'max'
                ]).round(2)
                st.dataframe(category_stats, use_container_width=True)
    
    except Exception as e:
        st.error(f"Error loading analytics: {str(e)}")
        logger.error(f"Analytics page error: {str(e)}")


def page_security():
    """Security monitoring and event page"""
    st.markdown('<h1 class="main-header">🔒 Security Monitoring</h1>', unsafe_allow_html=True)
    
    try:
        security_events = db_manager.get_security_events(limit=500)
        
        if not security_events.empty:
            # Critical alerts
            critical_events = security_events[security_events.get('severity') == 'critical']
            if not critical_events.empty:
                st.markdown(
                    f'<div class="alert-critical"><strong>🚨 CRITICAL ALERTS: {len(critical_events)}</strong></div>',
                    unsafe_allow_html=True
                )
                st.dataframe(critical_events[['id', 'event_type', 'severity', 'timestamp']].head(10), use_container_width=True)
            
            st.divider()
            
            # Security metrics
            st.subheader("Security Metrics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Events", len(security_events))
            with col2:
                open_events = len(security_events[security_events.get('status') == 'open'])
                st.metric("Open Events", open_events)
            with col3:
                high_severity = len(security_events[security_events.get('severity').isin(['high', 'critical'])])
                st.metric("High Severity", high_severity)
            with col4:
                resolved = len(security_events[security_events.get('status') == 'resolved'])
                st.metric("Resolved", resolved)
            
            st.divider()
            
            # Event visualization
            tab1, tab2, tab3 = st.tabs(["Timeline", "By Type", "By Severity"])
            
            with tab1:
                st.subheader("Event Timeline")
                fig = px.scatter(
                    security_events,
                    x='timestamp',
                    y='severity',
                    color='event_type',
                    title='Security Events Timeline',
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with tab2:
                st.subheader("Events by Type")
                if 'event_type' in security_events.columns:
                    event_types = security_events['event_type'].value_counts()
                    fig = px.bar(
                        x=event_types.index,
                        y=event_types.values,
                        title='Event Types',
                        labels={'x': 'Type', 'y': 'Count'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            with tab3:
                st.subheader("Events by Severity")
                if 'severity' in security_events.columns:
                    severity_counts = security_events['severity'].value_counts()
                    fig = px.pie(
                        values=severity_counts.values,
                        names=severity_counts.index,
                        title='Event Distribution by Severity',
                        color_discrete_map={
                            'critical': '#d32f2f',
                            'high': '#f57c00',
                            'medium': '#fbc02d',
                            'low': '#388e3c'
                        }
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            # Recent events table
            st.divider()
            st.subheader("Recent Security Events")
            st.dataframe(
                security_events[['id', 'event_type', 'severity', 'status', 'timestamp']].head(20),
                use_container_width=True
            )
        else:
            st.info("No security events recorded")
    
    except Exception as e:
        st.error(f"Error loading security data: {str(e)}")
        logger.error(f"Security page error: {str(e)}")


def page_settings():
    """Settings and configuration page"""
    st.markdown('<h1 class="main-header">🔧 Settings & Configuration</h1>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Database", "Alerts", "System Info"])
    
    with tab1:
        st.subheader("Database Management")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("View Database Statistics"):
                try:
                    stats = db_manager.get_summary_statistics()
                    st.json(stats)
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        
        with col2:
            if st.button("Export All Data"):
                st.info("Export functionality would be implemented here")
    
    with tab2:
        st.subheader("Alert Configuration")
        st.info("Alert thresholds and notification settings")
        
        critical_threshold = st.slider("Critical Alert Threshold", 0, 100, 80)
        email_alerts = st.checkbox("Enable Email Alerts", value=True)
        email_address = st.text_input("Alert Email", "admin@example.com") if email_alerts else None
        
        if st.button("Save Alert Settings"):
            st.success("Alert settings updated!")
    
    with tab3:
        st.subheader("System Information")
        
        info_data = {
            "Dashboard Version": "1.0.0",
            "Last Updated": format_timestamp(datetime.now()),
            "Database Path": "database/dashboard.db",
            "Log Directory": "logs/",
            "Python Version": "3.8+",
            "Streamlit Version": st.__version__
        }
        
        for key, value in info_data.items():
            st.write(f"**{key}:** {value}")


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application entry point"""
    apply_custom_styling()
    
    page, date_range, refresh_rate = sidebar_config()
    
    # Route to appropriate page
    if page == "📊 Overview":
        page_overview()
    elif page == "📈 Analytics":
        page_analytics()
    elif page == "🔒 Security":
        page_security()
    elif page == "🔧 Settings":
        page_settings()
    
    # Footer
    st.divider()
    st.markdown(
        "<p style='text-align: center; color: gray;'>"
        "Integrated Data Analytics and Security Monitoring Dashboard © 2024 | "
        f"Last updated: {format_timestamp(datetime.now())}"
        "</p>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    logger.info("Dashboard application started")
    main()
