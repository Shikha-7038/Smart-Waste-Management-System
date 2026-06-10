"""
Chart Components for Dashboard
Creates various charts for data visualization
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple

def create_fill_trend_chart(
    df: pd.DataFrame,
    bin_id: str = None,
    height: int = 400,
    show_threshold: bool = True
) -> go.Figure:
    """
    Create fill level trend line chart
    
    Args:
        df: DataFrame with timestamp and fill_percentage columns
        bin_id: Specific bin ID to filter (optional)
        height: Chart height in pixels
        show_threshold: Whether to show alert threshold line
    
    Returns:
        Plotly figure object
    """
    
    # Filter data if needed
    if bin_id and 'bin_id' in df.columns:
        df = df[df['bin_id'] == bin_id]
    
    # Ensure timestamp is datetime
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Create line chart
    fig = go.Figure()
    
    # Add fill line
    fig.add_trace(go.Scatter(
        x=df['timestamp'] if 'timestamp' in df.columns else df.index,
        y=df['fill_percentage'],
        mode='lines+markers',
        name='Fill Level',
        line=dict(color='#2E7D32', width=2),
        marker=dict(size=4, color='#4CAF50'),
        fill='tozeroy',
        fillcolor='rgba(76, 175, 80, 0.1)'
    ))
    
    # Add threshold line
    if show_threshold:
        fig.add_hline(
            y=80, 
            line_dash="dash", 
            line_color="red",
            annotation_text="Alert Threshold (80%)",
            annotation_position="top right"
        )
    
    # Add critical line
    fig.add_hline(
        y=90,
        line_dash="dot",
        line_color="orange",
        annotation_text="Critical (90%)",
        annotation_position="bottom right"
    )
    
    # Update layout
    fig.update_layout(
        title="Fill Level Trend",
        xaxis_title="Time",
        yaxis_title="Fill Percentage (%)",
        yaxis_range=[0, 100],
        height=height,
        hovermode='x unified',
        template='plotly_white',
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01
        )
    )
    
    return fig


def create_alert_frequency_chart(
    alerts_df: pd.DataFrame,
    period: str = 'hour',
    height: int = 350
) -> go.Figure:
    """
    Create alert frequency bar chart
    
    Args:
        alerts_df: DataFrame with timestamp column
        period: Aggregation period ('hour', 'day', 'week')
        height: Chart height
    
    Returns:
        Plotly figure
    """
    
    if alerts_df.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No alerts recorded",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        return fig
    
    # Convert timestamp
    alerts_df['timestamp'] = pd.to_datetime(alerts_df['timestamp'])
    
    # Aggregate by period
    if period == 'hour':
        alerts_df['period'] = alerts_df['timestamp'].dt.strftime('%Y-%m-%d %H:00')
        title = "Alert Frequency by Hour"
    elif period == 'day':
        alerts_df['period'] = alerts_df['timestamp'].dt.strftime('%Y-%m-%d')
        title = "Alert Frequency by Day"
    else:
        alerts_df['period'] = alerts_df['timestamp'].dt.strftime('%Y-W%W')
        title = "Alert Frequency by Week"
    
    # Count alerts per period
    freq_df = alerts_df.groupby('period').size().reset_index(name='count')
    
    # Create bar chart
    fig = px.bar(
        freq_df,
        x='period',
        y='count',
        title=title,
        labels={'period': 'Time Period', 'count': 'Number of Alerts'},
        color='count',
        color_continuous_scale=['#4CAF50', '#FFC107', '#F44336']
    )
    
    fig.update_layout(
        height=height,
        xaxis_tickangle=-45,
        showlegend=False
    )
    
    return fig


def create_bin_comparison_chart(
    bins_data: Dict[str, float],
    height: int = 400,
    sort_by: str = 'value'
) -> go.Figure:
    """
    Create bar chart comparing fill levels across bins
    
    Args:
        bins_data: Dictionary of bin names to fill percentages
        height: Chart height
        sort_by: Sort method ('value', 'name', or 'none')
    
    Returns:
        Plotly figure
    """
    
    # Create DataFrame
    df = pd.DataFrame([
        {'Bin': name, 'Fill %': value} 
        for name, value in bins_data.items()
    ])
    
    # Sort
    if sort_by == 'value':
        df = df.sort_values('Fill %', ascending=False)
    elif sort_by == 'name':
        df = df.sort_values('Bin')
    
    # Determine colors based on fill level
    colors = []
    for fill in df['Fill %']:
        if fill >= 90:
            colors.append('#f44336')
        elif fill >= 80:
            colors.append('#ff9800')
        elif fill >= 60:
            colors.append('#ffc107')
        elif fill >= 30:
            colors.append('#4caf50')
        else:
            colors.append('#2196f3')
    
    # Create bar chart
    fig = go.Figure(go.Bar(
        x=df['Bin'],
        y=df['Fill %'],
        marker_color=colors,
        text=df['Fill %'].round(1),
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>Fill: %{y:.1f}%<extra></extra>'
    ))
    
    # Add threshold line
    fig.add_hline(y=80, line_dash="dash", line_color="red",
                  annotation_text="Alert Threshold")
    
    fig.update_layout(
        title="Bin Fill Level Comparison",
        xaxis_title="Bin",
        yaxis_title="Fill Percentage (%)",
        yaxis_range=[0, 100],
        height=height,
        template='plotly_white'
    )
    
    return fig


def create_heatmap(
    df: pd.DataFrame,
    date_col: str = 'timestamp',
    value_col: str = 'fill_percentage',
    bin_col: str = 'bin_id',
    height: int = 500
) -> go.Figure:
    """
    Create heatmap showing fill levels over time for multiple bins
    
    Args:
        df: DataFrame with timestamp, fill_percentage, and bin_id columns
        date_col: Date column name
        value_col: Value column name
        bin_col: Bin ID column name
        height: Chart height
    
    Returns:
        Plotly figure
    """
    
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", xref="paper", 
                          yref="paper", x=0.5, y=0.5, showarrow=False)
        return fig
    
    # Prepare data for heatmap
    df['date'] = pd.to_datetime(df[date_col]).dt.date
    pivot_df = df.pivot_table(
        index=bin_col,
        columns='date',
        values=value_col,
        aggfunc='mean'
    )
    
    # Create heatmap
    fig = go.Figure(data=go.Heatmap(
        z=pivot_df.values,
        x=pivot_df.columns,
        y=pivot_df.index,
        colorscale=[
            [0, '#2196f3'],
            [0.3, '#4caf50'],
            [0.6, '#ffc107'],
            [0.8, '#ff9800'],
            [1, '#f44336']
        ],
        zmin=0,
        zmax=100,
        text=pivot_df.values.round(1),
        texttemplate='%{text}%',
        textfont={"size": 10},
        hovertemplate='Bin: %{y}<br>Date: %{x}<br>Fill: %{z:.1f}%<extra></extra>'
    ))
    
    fig.update_layout(
        title="Fill Level Heatmap - Bins Over Time",
        xaxis_title="Date",
        yaxis_title="Bin",
        height=height,
        template='plotly_white'
    )
    
    return fig


def create_predictive_chart(
    historical_fills: List[float],
    predicted_fills: List[float],
    historical_labels: List[str],
    prediction_labels: List[str],
    height: int = 400
) -> go.Figure:
    """
    Create chart showing historical data and predictions
    
    Args:
        historical_fills: Historical fill percentages
        predicted_fills: Predicted fill percentages
        historical_labels: Labels for historical data
        prediction_labels: Labels for predictions
        height: Chart height
    
    Returns:
        Plotly figure
    """
    
    fig = go.Figure()
    
    # Historical data
    fig.add_trace(go.Scatter(
        x=historical_labels,
        y=historical_fills,
        mode='lines+markers',
        name='Historical',
        line=dict(color='#2196f3', width=2),
        marker=dict(size=6, color='#2196f3')
    ))
    
    # Predictions
    fig.add_trace(go.Scatter(
        x=prediction_labels,
        y=predicted_fills,
        mode='lines+markers',
        name='Predicted',
        line=dict(color='#ff9800', width=2, dash='dash'),
        marker=dict(size=6, color='#ff9800', symbol='diamond')
    ))
    
    # Alert threshold
    fig.add_hline(y=80, line_dash="dash", line_color="red",
                  annotation_text="Alert Threshold")
    
    fig.update_layout(
        title="Fill Level Prediction",
        xaxis_title="Time",
        yaxis_title="Fill Percentage (%)",
        yaxis_range=[0, 100],
        height=height,
        template='plotly_white',
        hovermode='x unified'
    )
    
    return fig


def create_donut_chart(
    value: float,
    title: str,
    max_value: float = 100,
    height: int = 250,
    width: int = 250
) -> go.Figure:
    """
    Create donut chart for single metric display
    
    Args:
        value: Current value
        title: Chart title
        max_value: Maximum value
        height: Chart height
        width: Chart width
    
    Returns:
        Plotly figure
    """
    
    # Determine color
    percentage = (value / max_value) * 100
    if percentage >= 90:
        colors = ['#f44336', '#ffcdd2']
    elif percentage >= 80:
        colors = ['#ff9800', '#ffe0b2']
    else:
        colors = ['#4caf50', '#c8e6c9']
    
    fig = go.Figure(data=[go.Pie(
        values=[value, max_value - value],
        labels=['Fill', 'Empty'],
        hole=0.6,
        marker_colors=colors,
        textinfo='none',
        hovertemplate='%{label}: %{value:.1f}%<extra></extra>'
    )])
    
    # Add annotation in center
    fig.add_annotation(
        x=0.5, y=0.5,
        text=f"{percentage:.0f}%",
        showarrow=False,
        font=dict(size=28, color=colors[0], family="bold"),
        xref="paper",
        yref="paper"
    )
    
    fig.update_layout(
        title=title,
        height=height,
        width=width,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.1)
    )
    
    return fig