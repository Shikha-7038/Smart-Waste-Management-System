"""
Gauge Components for Dashboard
Creates visual gauges for fill level display
"""

import streamlit as st
import plotly.graph_objects as go
from typing import Optional, List, Dict

def create_gauge(
    value: float,
    title: str = "Fill Level",
    min_value: float = 0,
    max_value: float = 100,
    threshold: float = 80,
    height: int = 250,
    width: int = None
) -> go.Figure:
    """
    Create a single gauge chart for fill level
    
    Args:
        value: Current fill percentage
        title: Gauge title
        min_value: Minimum value
        max_value: Maximum value
        threshold: Alert threshold value
        height: Figure height in pixels
        width: Figure width in pixels
    
    Returns:
        Plotly figure object
    """
    
    # Determine color based on value
    if value >= 90:
        color = "#f44336"  # Red - Critical
    elif value >= threshold:
        color = "#ff9800"  # Orange - Warning
    else:
        color = "#4caf50"  # Green - Normal
    
    # Create gauge chart
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        title={'text': title, 'font': {'size': 20}},
        delta={'reference': threshold, 'relative': False},
        gauge={
            'axis': {'range': [min_value, max_value], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': color, 'thickness': 0.3},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [min_value, threshold], 'color': "#e8f5e9"},
                {'range': [threshold, max_value], 'color': "#ffebee"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': threshold
            }
        }
    ))
    
    fig.update_layout(
        height=height,
        width=width,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={'color': "#263238"}
    )
    
    return fig


def create_fill_gauge(
    fill_percentage: float,
    bin_name: str = "Bin",
    show_value: bool = True,
    height: int = 200
) -> go.Figure:
    """
    Create a simplified fill gauge for bin status
    
    Args:
        fill_percentage: Current fill level
        bin_name: Name of the bin
        show_value: Whether to show numeric value
        height: Figure height
    
    Returns:
        Plotly figure object
    """
    
    # Determine color and status
    if fill_percentage >= 90:
        color = "#f44336"
        status = "CRITICAL"
    elif fill_percentage >= 80:
        color = "#ff9800"
        status = "ALERT"
    elif fill_percentage >= 60:
        color = "#ffc107"
        status = "HIGH"
    elif fill_percentage >= 30:
        color = "#4caf50"
        status = "MEDIUM"
    else:
        color = "#2196f3"
        status = "LOW"
    
    # Create bullet gauge
    fig = go.Figure(go.Indicator(
        mode="gauge",
        value=fill_percentage,
        title={'text': f"{bin_name}<br><span style='font-size:12px'>{status}</span>", 
               'font': {'size': 14}},
        gauge={
            'axis': {'range': [0, 100], 'visible': False},
            'bar': {'color': color, 'thickness': 0.5},
            'bgcolor': "#f5f5f5",
            'steps': [
                {'range': [0, 30], 'color': "#e3f2fd"},
                {'range': [30, 60], 'color': "#e8f5e9"},
                {'range': [60, 80], 'color': "#fff3e0"},
                {'range': [80, 100], 'color': "#ffebee"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 2},
                'thickness': 0.6,
                'value': 80
            }
        }
    ))
    
    if show_value:
        fig.add_annotation(
            x=0.5,
            y=0.3,
            text=f"{fill_percentage:.1f}%",
            showarrow=False,
            font=dict(size=24, color=color, family="bold"),
            xref="paper",
            yref="paper"
        )
    
    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=60, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    
    return fig


def create_multi_gauge(
    bins_data: Dict[str, float],
    cols: int = 3,
    height: int = 200
) -> List[go.Figure]:
    """
    Create multiple gauges for multiple bins
    
    Args:
        bins_data: Dictionary of bin names to fill percentages
        cols: Number of columns
        height: Height of each gauge
    
    Returns:
        List of Plotly figures
    """
    
    figures = []
    
    for bin_name, fill in bins_data.items():
        fig = create_fill_gauge(fill, bin_name, height=height)
        figures.append(fig)
    
    return figures


def create_gauge_grid(
    bins: List[Dict],
    cols: int = 3,
    use_container_width: bool = True
) -> None:
    """
    Display a grid of gauge charts in Streamlit
    
    Args:
        bins: List of dictionaries with 'name' and 'fill' keys
        cols: Number of columns in the grid
        use_container_width: Whether to use full container width
    """
    
    # Create columns
    columns = st.columns(cols)
    
    for idx, bin_data in enumerate(bins):
        col_idx = idx % cols
        with columns[col_idx]:
            fig = create_fill_gauge(
                bin_data['fill'],
                bin_data['name'],
                height=200
            )
            st.plotly_chart(fig, use_container_width=use_container_width)


def create_radial_gauge(
    value: float,
    title: str,
    subtitle: str = "",
    min_value: float = 0,
    max_value: float = 100,
    threshold: float = 80,
    size: int = 300
) -> go.Figure:
    """
    Create a radial gauge with custom styling
    
    Args:
        value: Current value
        title: Gauge title
        subtitle: Subtitle text
        min_value: Minimum value
        max_value: Maximum value
        threshold: Threshold line
        size: Figure size
    
    Returns:
        Plotly figure
    """
    
    # Determine color
    if value >= 90:
        color = "#d32f2f"
    elif value >= threshold:
        color = "#f57c00"
    else:
        color = "#388e3c"
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={
            'text': f"{title}<br><span style='font-size:12px'>{subtitle}</span>",
            'font': {'size': 16, 'color': "#263238"}
        },
        number={'font': {'size': 40, 'color': color}},
        gauge={
            'axis': {'range': [min_value, max_value], 'tickwidth': 1},
            'bar': {'color': color, 'thickness': 0.4},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "#bdbdbd",
            'steps': [
                {'range': [min_value, threshold], 'color': "#c8e6c9"},
                {'range': [threshold, max_value], 'color': "#ffcdd2"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 3},
                'thickness': 0.8,
                'value': threshold
            }
        }
    ))
    
    fig.update_layout(
        height=size,
        width=size,
        margin=dict(l=30, r=30, t=50, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    
    return fig


def create_horizontal_gauge(
    value: float,
    max_value: float = 100,
    height: int = 30,
    show_label: bool = True
) -> str:
    """
    Create an HTML/CSS horizontal gauge (for use with st.markdown)
    
    Args:
        value: Current value (0-100)
        max_value: Maximum value
        height: Height in pixels
        show_label: Whether to show percentage label
    
    Returns:
        HTML string for the gauge
    """
    
    percentage = (value / max_value) * 100
    
    # Determine color
    if percentage >= 90:
        color = "#f44336"
    elif percentage >= 80:
        color = "#ff9800"
    elif percentage >= 60:
        color = "#ffc107"
    else:
        color = "#4caf50"
    
    html = f"""
    <div style="margin: 10px 0;">
        <div style="background-color: #e0e0e0; border-radius: 15px; height: {height}px; overflow: hidden;">
            <div style="background-color: {color}; width: {percentage}%; height: 100%; border-radius: 15px; 
                        transition: width 0.5s ease;">
            </div>
        </div>
    """
    
    if show_label:
        html += f"""
        <div style="text-align: center; margin-top: 5px; font-size: 12px; color: #666;">
            {percentage:.1f}%
        </div>
        """
    
    html += "</div>"
    
    return html