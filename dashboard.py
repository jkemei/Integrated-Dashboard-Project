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
try:
    import analytics as analytics
except Exception:
    analytics = None
try:
    import security_monitor as secmon
except Exception:
    secmon = None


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
    # Load sales/business data using analytics helpers when available
    data = pd.DataFrame()
    if analytics is not None:
        try:
            # prefer DB table if present
            if db_manager:
                # try load from DB table named 'business_data' or fallback to CSV
                try:
                    data = db_manager.read_table('business_data')
                except Exception:
                    data = analytics.load_sales_data(source='data/business_data.csv')
            else:
                data = analytics.load_sales_data(source='data/business_data.csv')
        except Exception:
            data = pd.DataFrame()
    else:
        # Fallback placeholder
        dates = pd.date_range(end=datetime.now(), periods=200)
        data = pd.DataFrame({
            "date": dates,
            "product": np.random.choice(["A","B","C"], size=200),
            "region": np.random.choice(["North","South","East","West"], size=200),
            "revenue": np.abs(np.random.randn(200).cumsum() + 1000),
            "quantity": np.random.randint(1,10, size=200),
            "customer_type": np.random.choice(["Consumer","Small Business","Enterprise"], size=200),
        })

    # Ensure date column exists and parsed
    if 'date' in data.columns:
        data['date'] = pd.to_datetime(data['date'], errors='coerce')
    elif 'timestamp' in data.columns:
        data['date'] = pd.to_datetime(data['timestamp'], errors='coerce')

    # Compute KPIs
    try:
        total_rev = analytics.total_revenue(data) if analytics else data.get('revenue', pd.Series()).sum()
    except Exception:
        total_rev = float(data.get('revenue', pd.Series()).sum()) if not data.empty else 0.0

    top_prods = analytics.top_products(data, n=10) if analytics else pd.DataFrame()
    region_perf = analytics.regional_performance(data) if analytics else pd.DataFrame()
    cust_seg = analytics.customer_segmentation(data) if analytics else pd.DataFrame()
    monthly = analytics.monthly_sales_trends(data, date_col='date') if analytics else pd.DataFrame()
    kpis = analytics.kpi_calculations(data, date_col='date') if analytics else {}

    # KPI summary cards
    c1, c2, c3, c4 = st.columns([2,2,2,2])
    with c1:
        _kpi_card('Total Revenue', f"${total_rev:,.2f}")
    with c2:
        _kpi_card('Total Orders', f"{kpis.get('total_orders', '—')}")
    with c3:
        _kpi_card('Average Order Value', f"${kpis.get('average_order_value', 0):,.2f}")
    with c4:
        mom = kpis.get('month_over_month_growth')
        mom_fmt = f"{mom:.1%}" if isinstance(mom, float) and not np.isnan(mom) else '—'
        _kpi_card('MoM Growth', mom_fmt)

    st.divider()

    # Interactive charts
    chart1, chart2 = st.columns([2,1])
    with chart1:
        st.subheader('Revenue Trends')
        if not monthly.empty:
            fig = px.line(monthly, x='period', y='revenue', title='Monthly Revenue', markers=True)
            fig.update_layout(template='plotly_white')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info('No monthly trend data available')

        st.subheader('Top Products')
        if not top_prods.empty:
            fig2 = px.bar(top_prods, x='product', y='revenue', title='Top Products by Revenue', text='revenue')
            fig2.update_traces(marker_color='indianred')
            fig2.update_layout(template='plotly_white')
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info('No product data available')

    with chart2:
        st.subheader('Sales by Region')
        if not region_perf.empty:
            fig3 = px.bar(region_perf, x='region', y='total_revenue', title='Revenue by Region', text='total_revenue')
            fig3.update_layout(template='plotly_white', yaxis_title='Revenue')
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info('No regional data available')

        st.subheader('Customer Distribution')
        if not cust_seg.empty:
            fig4 = px.pie(cust_seg, names='customer_type', values='total_revenue', title='Revenue by Customer Type', hole=0.4)
            fig4.update_layout(template='plotly_white')
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info('No customer segmentation available')

    st.divider()
    st.subheader('Data Preview')
    st.dataframe(data.head(100), use_container_width=True)


def page_security(date_range):
    st.markdown("<h1 style='color:#0b2545'>Security Monitoring</h1>", unsafe_allow_html=True)
    st.markdown("Monitor threats, events, and security KPIs.")
    # Load and analyze security logs using security_monitor when available
    logs = pd.DataFrame()
    outputs = {}
    if secmon is not None:
        try:
            if db_manager:
                try:
                    logs = db_manager.read_table('security_logs')
                except Exception:
                    logs = secmon.load_security_logs(source='data/security_logs.csv')
            else:
                logs = secmon.load_security_logs(source='data/security_logs.csv')

            outputs = secmon.prepare_streamlit_outputs(logs)
        except Exception:
            logs = pd.DataFrame()
            outputs = {}
    else:
        # fallback synthetic events
        logs = pd.DataFrame({
            "timestamp": pd.date_range(end=datetime.now(), periods=50),
            "event_type": np.random.choice(["login", "sql_injection", "malware"], 50),
            "severity": np.random.choice(["low", "medium", "high", "critical"], 50),
            "ip_address": [f"192.0.2.{i%10}" for i in range(50)],
            "user": np.random.choice(["alice","bob","carol"], 50)
        })

    total_events = len(logs)
    critical = len(logs[logs.get('severity') == 'critical']) if not logs.empty else 0
    alerts_df = outputs.get('alerts', pd.DataFrame()) if isinstance(outputs, dict) else pd.DataFrame()

    # KPI cards
    col1, col2 = st.columns(2)
    with col1:
        st.metric('Total Events', f"{total_events}")
    with col2:
        st.metric('Critical Events', f"{critical}")

    st.divider()

    # Layout: left for timeline & spikes, right for suspicious IPs & alerts
    left, right = st.columns([2, 1])
    with left:
        st.subheader('Event Timeline & Spike Detection')
        if not logs.empty:
            # timeline of events colored by severity
            tl_fig = px.scatter(logs, x='timestamp', y='severity', color='event_type', title='Events Timeline')
            tl_fig.update_layout(template='plotly_white')
            st.plotly_chart(tl_fig, use_container_width=True)

        spikes = outputs.get('spikes', pd.DataFrame()) if isinstance(outputs, dict) else pd.DataFrame()
        if not spikes.empty:
            st.subheader('Failed Login Spikes')
            try:
                spikes_plot = spikes.copy()
                if 'window_start' in spikes_plot.columns:
                    spikes_plot['window_start'] = pd.to_datetime(spikes_plot['window_start'])
                    fig_spike = px.bar(spikes_plot, x='window_start', y='failed_count', title='Failed Logins per Window')
                    fig_spike.update_layout(template='plotly_white')
                    st.plotly_chart(fig_spike, use_container_width=True)
            except Exception:
                st.info('Unable to render spike chart')
        else:
            st.info('No spike events detected')

    with right:
        st.subheader('Suspicious IPs')
        suspicious = outputs.get('suspicious_ips', pd.DataFrame()) if isinstance(outputs, dict) else pd.DataFrame()
        if not suspicious.empty:
            st.dataframe(suspicious.head(20), use_container_width=True)
            try:
                fig_ip = px.bar(suspicious.head(20), x='ip_address', y='failures', title='Top Suspicious IPs')
                fig_ip.update_layout(template='plotly_white')
                st.plotly_chart(fig_ip, use_container_width=True)
            except Exception:
                pass
        else:
            st.info('No suspicious IPs identified')

        st.subheader('Alerts')
        if not alerts_df.empty:
            st.dataframe(alerts_df[['timestamp', 'alert_type', 'ip_address', 'user', 'score', 'message']].head(50), use_container_width=True)
        else:
            st.info('No alerts generated')

    st.divider()
    st.subheader('Recent Logs')
    st.dataframe(logs.tail(200), use_container_width=True)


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
