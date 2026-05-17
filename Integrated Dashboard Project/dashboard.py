"""
Professional Streamlit multi-page dashboard

Features:
- Responsive layout with columns
- Sidebar navigation for multiple pages
- Placeholders for KPIs, charts, alerts, and data tables
- Clean enterprise styling

Run: `streamlit run dashboard.py` or `python -m streamlit run dashboard.py`
"""

from datetime import datetime, timedelta
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Try to import database/analytics modules when available
try:
    from database import db_manager
except Exception:
    db_manager = None


# Page configuration
st.set_page_config(page_title="Integrated Analytics & Security Dashboard",
                   page_icon="🛡️",
                   layout="wide",
                   initial_sidebar_state="expanded")


def _apply_styles():
    """Enterprise CSS styling for a clean, professional look"""
    st.markdown(
        """
        <style>
        /* Page */
        .stApp { background-color: #f7f9fb; }
        /* Header */
        .header-title { font-size:28px; font-weight:700; color:#0b2545; }
        .header-sub { color:#6b7280; margin-bottom:18px }
        /* KPI cards */
        .kpi { background: white; padding: 14px; border-radius: 8px; box-shadow: 0 1px 3px rgba(12,24,48,0.06); }
        .kpi-label { color:#6b7280; font-size:12px }
        .kpi-value { font-size:20px; font-weight:700; color:#0b2545 }
        /* Alerts */
        .alert { padding:12px; border-radius:8px; margin-bottom:12px }
        .alert-critical { background:#fff2f2; border-left:4px solid #d32f2f }
        .alert-warning { background:#fff8e1; border-left:4px solid #f59e0b }
        </style>
        """,
        unsafe_allow_html=True,
    )


def sidebar_nav():
    """Sidebar navigation and global filters"""
    with st.sidebar:
        st.markdown("<div class='header-title'>Integrated Dashboard</div>", unsafe_allow_html=True)
        st.markdown("<div class='header-sub'>Analytics & Security Monitoring</div>", unsafe_allow_html=True)

        page = st.radio("Navigate", [
            "Overview",
            "Business Analytics",
            "Security Monitoring",
            "Data Management",
            "System Logs",
        ])

        st.divider()
        st.markdown("**Filters**")
        date_range = st.date_input("Date range",
                                   value=(datetime.now() - timedelta(days=30), datetime.now()))
        st.markdown("---")
        return page, date_range


def _kpi_card(label: str, value: str, delta: str = ""):
    col = st.container()
    col.markdown(
        f"<div class='kpi'><div class='kpi-label'>{label}</div><div class='kpi-value'>{value} {delta}</div></div>",
        unsafe_allow_html=True,
    )


def page_overview(date_range):
    st.markdown("<h1 style='color:#0b2545'>Overview</h1>", unsafe_allow_html=True)
    st.markdown("Enterprise summary of KPIs, alerts, and trends.")

    # KPI row
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        _kpi_card("Analytics Records", "—")
    with k2:
        _kpi_card("Active Alerts", "—")
    with k3:
        _kpi_card("Avg. Response Time", "—")
    with k4:
        _kpi_card("System Health", "—")

    st.divider()

    # Alerts and trend charts
    left, right = st.columns([2, 1])

    with left:
        st.subheader("Key Trends")
        # Placeholder time series
        x = pd.date_range(end=datetime.now(), periods=30)
        y = np.random.randn(30).cumsum() + 50
        df = pd.DataFrame({"timestamp": x, "metric": y})
        fig = px.line(df, x="timestamp", y="metric", title="Metric Trend")
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Top Categories")
        cat_df = pd.DataFrame({"category": ["A", "B", "C", "D"], "value": [120, 80, 60, 30]})
        fig2 = px.bar(cat_df, x="category", y="value", title="Category Breakdown")
        st.plotly_chart(fig2, use_container_width=True)

    with right:
        st.subheader("Recent Alerts")
        st.markdown("<div class='alert alert-critical'>🚨 Critical: Suspicious login attempts detected</div>", unsafe_allow_html=True)
        st.markdown("<div class='alert alert-warning'>⚠️ Warning: High memory usage observed</div>", unsafe_allow_html=True)
        st.divider()
        st.subheader("Quick Actions")
        if st.button("Acknowledge Alerts"):
            st.success("Alerts acknowledged")


def page_analytics(date_range):
    st.markdown("<h1 style='color:#0b2545'>Business Analytics</h1>", unsafe_allow_html=True)
    st.markdown("Analyze performance metrics and business KPIs.")

    # Load data from db if available
    if db_manager:
        try:
            data = db_manager.get_analytics_data(limit=1000)
        except Exception:
            data = pd.DataFrame()
    else:
        # Placeholder synthetic data
        dates = pd.date_range(end=datetime.now(), periods=200)
        data = pd.DataFrame({
            "timestamp": dates,
            "metric_value": np.abs(np.random.randn(200).cumsum() + 100),
            "category": np.random.choice(["web", "api", "db"], size=200),
        })

    # Summary KPIs
    total = len(data)
    mean_val = data["metric_value"].mean()
    max_val = data["metric_value"].max()

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Total Records", f"{total}")
    with c2:
        st.metric("Mean Metric", f"{mean_val:.2f}")
    with c3:
        st.metric("Max Metric", f"{max_val:.2f}")

    st.divider()

    tab1, tab2 = st.tabs(["Time Series", "Distribution"])
    with tab1:
        fig = px.line(data, x="timestamp", y="metric_value", color="category", title="Metric Over Time")
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        fig = px.histogram(data, x="metric_value", nbins=40, title="Value Distribution")
        st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("Raw Data Preview")
    st.dataframe(data.head(50), use_container_width=True)


def page_security(date_range):
    st.markdown("<h1 style='color:#0b2545'>Security Monitoring</h1>", unsafe_allow_html=True)
    st.markdown("Monitor threats, events, and security KPIs.")

    # Load security events if available
    if db_manager:
        try:
            events = db_manager.get_security_events(limit=500)
        except Exception:
            events = pd.DataFrame()
    else:
        events = pd.DataFrame({
            "timestamp": pd.date_range(end=datetime.now(), periods=50),
            "event_type": np.random.choice(["login", "sql_injection", "malware"], 50),
            "severity": np.random.choice(["low", "medium", "high", "critical"], 50),
        })

    # KPIs
    total_events = len(events)
    critical = len(events[events.get("severity") == "critical"]) if not events.empty else 0

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Events", total_events)
    with col2:
        st.metric("Critical Events", critical)

    st.divider()
    st.subheader("Event Timeline")
    if not events.empty:
        fig = px.scatter(events, x="timestamp", y="severity", color="event_type", title="Events Timeline")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No security events available")

    st.divider()
    st.subheader("Recent Events")
    st.dataframe(events.head(100), use_container_width=True)


def page_data_management(date_range):
    st.markdown("<h1 style='color:#0b2545'>Data Management</h1>", unsafe_allow_html=True)
    st.markdown("Upload, validate, and manage datasets.")

    uploaded = st.file_uploader("Upload CSV", type=["csv"], accept_multiple_files=False)
    if uploaded:
        df = pd.read_csv(uploaded)
        st.success(f"Loaded {len(df)} rows")
        st.dataframe(df.head(100), use_container_width=True)
        if st.button("Save to database"):
            st.info("Save functionality not implemented in this placeholder")
    else:
        st.info("No file uploaded — use the sample data below")
        sample = pd.DataFrame({
            "id": range(1, 11),
            "value": np.random.rand(10) * 100,
            "category": np.random.choice(["alpha", "beta"], 10),
        })
        st.dataframe(sample, use_container_width=True)


def page_logs(date_range):
    st.markdown("<h1 style='color:#0b2545'>System Logs</h1>", unsafe_allow_html=True)
    st.markdown("Review recent system logs and diagnostics.")

    # Show recent log files in logs/ if present
    try:
        import os
        log_dir = os.path.join("logs")
        if os.path.exists(log_dir):
            files = [f for f in os.listdir(log_dir) if f.endswith('.log')]
            file = st.selectbox("Select log file", options=[None] + files)
            if file:
                with open(os.path.join(log_dir, file), 'r', encoding='utf-8', errors='ignore') as fh:
                    st.text_area("Log content", fh.read(), height=400)
        else:
            st.info("No logs directory found — logs will appear here when available.")
    except Exception:
        st.error("Failed to load logs — filesystem access may be restricted.")


def main():
    _apply_styles()
    page, date_range = sidebar_nav()

    if page == "Overview":
        page_overview(date_range)
    elif page == "Business Analytics":
        page_analytics(date_range)
    elif page == "Security Monitoring":
        page_security(date_range)
    elif page == "Data Management":
        page_data_management(date_range)
    elif page == "System Logs":
        page_logs(date_range)

    st.markdown("---")
    st.markdown("<div style='text-align:center; color:#6b7280'>Integrated Analytics & Security Dashboard © 2026</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
