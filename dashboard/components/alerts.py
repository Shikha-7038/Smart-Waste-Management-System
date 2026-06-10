"""
Alert Components for Dashboard
Creates alert panels and notification widgets
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from typing import List, Dict, Callable, Optional
from dataclasses import dataclass

@dataclass
class Alert:
    """Alert data structure"""
    bin_id: str
    fill_percentage: float
    message: str
    timestamp: datetime
    severity: str  # 'warning', 'critical', 'emergency'
    acknowledged: bool = False

class AlertPanel:
    """
    Interactive alert panel for displaying and managing alerts
    """
    
    def __init__(self, alerts: List[Alert] = None):
        self.alerts = alerts or []
        self.on_acknowledge_callback = None
    
    def set_callback(self, callback: Callable):
        """Set callback for acknowledge action"""
        self.on_acknowledge_callback = callback
    
    def add_alert(self, alert: Alert):
        """Add a new alert"""
        self.alerts.append(alert)
    
    def acknowledge_alert(self, alert_index: int):
        """Mark alert as acknowledged"""
        if 0 <= alert_index < len(self.alerts):
            self.alerts[alert_index].acknowledged = True
            if self.on_acknowledge_callback:
                self.on_acknowledge_callback(self.alerts[alert_index])
    
    def get_active_alerts(self) -> List[Alert]:
        """Get unacknowledged alerts"""
        return [a for a in self.alerts if not a.acknowledged]
    
    def render(self, container=None):
        """Render alert panel in Streamlit"""
        
        active_alerts = self.get_active_alerts()
        
        if not active_alerts:
            if container:
                with container:
                    st.success("✅ No active alerts. All bins are within normal range!")
            else:
                st.success("✅ No active alerts. All bins are within normal range!")
            return
        
        # Display alert count
        severity_count = {
            'emergency': len([a for a in active_alerts if a.severity == 'emergency']),
            'critical': len([a for a in active_alerts if a.severity == 'critical']),
            'warning': len([a for a in active_alerts if a.severity == 'warning'])
        }
        
        if container:
            alert_container = container
        else:
            alert_container = st
        
        # Show alert summary
        col1, col2, col3 = alert_container.columns(3)
        with col1:
            st.metric("🔴 Emergency", severity_count['emergency'], 
                     delta="Immediate action needed" if severity_count['emergency'] > 0 else None)
        with col2:
            st.metric("🟠 Critical", severity_count['critical'])
        with col3:
            st.metric("🟡 Warning", severity_count['warning'])
        
        # Display each alert
        for idx, alert in enumerate(active_alerts):
            with alert_container.container():
                self._render_alert_card(alert, idx)
    
    def _render_alert_card(self, alert: Alert, idx: int):
        """Render individual alert card"""
        
        # Set colors based on severity
        if alert.severity == 'emergency':
            bg_color = "#ffebee"
            border_color = "#d32f2f"
            icon = "🚨"
        elif alert.severity == 'critical':
            bg_color = "#fff3e0"
            border_color = "#f57c00"
            icon = "⚠️"
        else:
            bg_color = "#fff9c4"
            border_color = "#fbc02d"
            icon = "⚡"
        
        # Create HTML card
        card_html = f"""
        <div style="
            background-color: {bg_color};
            border-left: 4px solid {border_color};
            border-radius: 8px;
            padding: 12px;
            margin-bottom: 10px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.12);
        ">
            <div style="display: flex; justify-content: space-between; align-items: start;">
                <div>
                    <span style="font-size: 20px; margin-right: 10px;">{icon}</span>
                    <strong>{alert.bin_id}</strong>
                    <span style="color: {border_color}; margin-left: 10px;">
                        {alert.fill_percentage:.1f}% Full
                    </span>
                </div>
                <span style="font-size: 11px; color: #666;">
                    {alert.timestamp.strftime('%H:%M:%S')}
                </span>
            </div>
            <div style="margin-top: 8px; font-size: 14px;">
                {alert.message}
            </div>
        </div>
        """
        
        st.markdown(card_html, unsafe_allow_html=True)
        
        # Add acknowledge button
        col1, col2, col3 = st.columns([3, 1, 1])
        with col2:
            if st.button(f"Acknowledge", key=f"ack_{idx}_{alert.timestamp}"):
                self.acknowledge_alert(idx)
                st.rerun()


class AlertWidget:
    """
    Widget for displaying alert metrics and trends
    """
    
    def __init__(self, alerts_df: pd.DataFrame = None):
        self.alerts_df = alerts_df
    
    def render_alert_stats(self):
        """Render alert statistics"""
        if self.alerts_df is None or self.alerts_df.empty:
            st.info("No alert data available")
            return
        
        # Convert timestamp
        self.alerts_df['timestamp'] = pd.to_datetime(self.alerts_df['timestamp'])
        
        # Calculate metrics
        total_alerts = len(self.alerts_df)
        alerts_last_24h = len(self.alerts_df[
            self.alerts_df['timestamp'] >= datetime.now() - pd.Timedelta(hours=24)
        ])
        
        # Most active bin
        most_active = self.alerts_df['bin_id'].mode()
        most_active_bin = most_active[0] if not most_active.empty else "None"
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Alerts", total_alerts)
        with col2:
            st.metric("Last 24 Hours", alerts_last_24h)
        with col3:
            avg_fill = self.alerts_df['fill_percentage'].mean()
            st.metric("Avg Alert Fill", f"{avg_fill:.1f}%")
        with col4:
            st.metric("Most Active Bin", most_active_bin)
    
    def render_alert_table(self, max_alerts: int = 20):
        """Render alerts in a table"""
        if self.alerts_df is None or self.alerts_df.empty:
            st.info("No alerts to display")
            return
        
        # Sort by timestamp descending
        display_df = self.alerts_df.sort_values('timestamp', ascending=False).head(max_alerts)
        
        # Format for display
        display_df['timestamp'] = pd.to_datetime(display_df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
        
        st.dataframe(
            display_df[['timestamp', 'bin_id', 'fill_percentage', 'message']],
            use_container_width=True,
            hide_index=True
        )


def create_alert_banner(
    message: str,
    severity: str = 'warning',
    dismissible: bool = True
):
    """
    Create an alert banner
    
    Args:
        message: Alert message
        severity: 'info', 'warning', 'error', 'success'
        dismissible: Whether banner can be dismissed
    """
    
    if severity == 'error':
        st.error(message, icon="🚨")
    elif severity == 'warning':
        st.warning(message, icon="⚠️")
    elif severity == 'success':
        st.success(message, icon="✅")
    else:
        st.info(message, icon="ℹ️")


def create_alert_summary_card(
    total_alerts: int,
    critical_alerts: int,
    warning_alerts: int,
    bins_affected: List[str]
):
    """
    Create a summary card for alerts
    
    Args:
        total_alerts: Total number of active alerts
        critical_alerts: Number of critical alerts
        warning_alerts: Number of warning alerts
        bins_affected: List of bin names with alerts
    """
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            "Total Alerts",
            total_alerts,
            delta="Needs attention" if total_alerts > 0 else None,
            delta_color="inverse"
        )
    
    with col2:
        st.metric("Critical", critical_alerts, delta="Immediate" if critical_alerts > 0 else None)
    
    with col3:
        st.metric("Warning", warning_alerts)
    
    if bins_affected:
        st.markdown(f"**Bins Affected:** {', '.join(bins_affected)}")
    
    if total_alerts > 0:
        st.progress(min(total_alerts / 10, 1.0), text="Alert Severity Index")