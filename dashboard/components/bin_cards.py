"""
Bin Card Components for Dashboard
Creates visual cards for displaying bin status
"""

import streamlit as st
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass

@dataclass
class BinInfo:
    """Bin information structure"""
    id: str
    name: str
    location: str
    fill_percentage: float
    status: str
    alert_triggered: bool
    last_updated: str
    distance_cm: float = 0.0

class BinCard:
    """
    Individual bin card component
    """
    
    def __init__(self, bin_info: BinInfo, on_click_callback: Callable = None):
        self.bin_info = bin_info
        self.on_click_callback = on_click_callback
    
    def render(self, container=None):
        """Render the bin card"""
        
        # Determine card style based on fill level
        fill = self.bin_info.fill_percentage
        
        if fill >= 90:
            border_color = "#f44336"
            bg_gradient = "linear-gradient(135deg, #ffffff, #ffebee)"
            status_icon = "🔴"
        elif fill >= 80:
            border_color = "#ff9800"
            bg_gradient = "linear-gradient(135deg, #ffffff, #fff3e0)"
            status_icon = "🟠"
        elif fill >= 60:
            border_color = "#ffc107"
            bg_gradient = "linear-gradient(135deg, #ffffff, #fff9c4)"
            status_icon = "🟡"
        elif fill >= 30:
            border_color = "#4caf50"
            bg_gradient = "linear-gradient(135deg, #ffffff, #e8f5e9)"
            status_icon = "🟢"
        else:
            border_color = "#2196f3"
            bg_gradient = "linear-gradient(135deg, #ffffff, #e3f2fd)"
            status_icon = "🔵"
        
        # Calculate progress bar color
        if fill >= 80:
            bar_color = "#f44336"
        elif fill >= 60:
            bar_color = "#ff9800"
        else:
            bar_color = "#4caf50"
        
        # Create HTML card
        card_html = f"""
        <div style="
            background: {bg_gradient};
            border-radius: 12px;
            padding: 16px;
            margin: 8px 0;
            border-left: 4px solid {border_color};
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: transform 0.2s, box-shadow 0.2s;
            cursor: pointer;
        "
        onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 8px rgba(0,0,0,0.15)';"
        onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 2px 4px rgba(0,0,0,0.1)';">
            
            <!-- Header -->
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <div>
                    <span style="font-size: 24px; margin-right: 8px;">{status_icon}</span>
                    <strong style="font-size: 16px;">{self.bin_info.name}</strong>
                </div>
                <div style="
                    background-color: {border_color}20;
                    padding: 4px 8px;
                    border-radius: 20px;
                    font-size: 11px;
                    color: {border_color};
                ">
                    {self.bin_info.status}
                </div>
            </div>
            
            <!-- Location -->
            <div style="font-size: 12px; color: #666; margin-bottom: 12px;">
                📍 {self.bin_info.location}
            </div>
            
            <!-- Fill Percentage -->
            <div style="margin-bottom: 8px;">
                <div style="display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 4px;">
                    <span>Fill Level</span>
                    <span><strong>{fill:.1f}%</strong></span>
                </div>
                <div style="
                    background-color: #e0e0e0;
                    border-radius: 10px;
                    height: 8px;
                    overflow: hidden;
                ">
                    <div style="
                        background-color: {bar_color};
                        width: {fill}%;
                        height: 100%;
                        border-radius: 10px;
                        transition: width 0.3s;
                    "></div>
                </div>
            </div>
            
            <!-- Details -->
            <div style="display: flex; justify-content: space-between; font-size: 11px; color: #888; margin-top: 12px;">
                <span>📏 Distance: {self.bin_info.distance_cm:.1f}cm</span>
                <span>🕐 {self.bin_info.last_updated}</span>
            </div>
        </div>
        """
        
        if container:
            with container:
                st.markdown(card_html, unsafe_allow_html=True)
        else:
            st.markdown(card_html, unsafe_allow_html=True)


class BinCardGrid:
    """
    Grid of bin cards for dashboard display
    """
    
    def __init__(self, bins: List[BinInfo], columns: int = 3):
        self.bins = bins
        self.columns = columns
        self.on_bin_click = None
    
    def set_click_handler(self, handler: Callable):
        """Set callback for bin card clicks"""
        self.on_bin_click = handler
    
    def render(self):
        """Render the bin card grid"""
        
        if not self.bins:
            st.info("No bins configured")
            return
        
        # Create grid columns
        cols = st.columns(self.columns)
        
        for idx, bin_info in enumerate(self.bins):
            col_idx = idx % self.columns
            with cols[col_idx]:
                card = BinCard(bin_info, self.on_bin_click)
                card.render()


class BinStatusCard:
    """
    Compact bin status card for sidebar or summary view
    """
    
    def __init__(self, bin_info: BinInfo):
        self.bin_info = bin_info
    
    def render_compact(self):
        """Render compact version of bin card"""
        
        fill = self.bin_info.fill_percentage
        
        # Determine color
        if fill >= 80:
            color = "#f44336"
        elif fill >= 60:
            color = "#ff9800"
        elif fill >= 30:
            color = "#4caf50"
        else:
            color = "#2196f3"
        
        compact_html = f"""
        <div style="
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 8px;
            margin: 4px 0;
            background-color: #f5f5f5;
            border-radius: 8px;
        ">
            <div style="display: flex; align-items: center;">
                <div style="
                    width: 8px;
                    height: 8px;
                    background-color: {color};
                    border-radius: 50%;
                    margin-right: 8px;
                "></div>
                <span style="font-size: 13px;">{self.bin_info.name}</span>
            </div>
            <div style="display: flex; align-items: center; gap: 8px;">
                <div style="
                    width: 60px;
                    background-color: #e0e0e0;
                    border-radius: 10px;
                    height: 4px;
                    overflow: hidden;
                ">
                    <div style="
                        background-color: {color};
                        width: {fill}%;
                        height: 100%;
                    "></div>
                </div>
                <span style="font-size: 12px; font-weight: 500;">{fill:.0f}%</span>
            </div>
        </div>
        """
        
        return compact_html
    
    def render_mini(self):
        """Render mini version (just indicator dot)"""
        
        fill = self.bin_info.fill_percentage
        
        if fill >= 80:
            color = "#f44336"
            tooltip = "Need attention"
        elif fill >= 60:
            color = "#ff9800"
            tooltip = "Monitor"
        else:
            color = "#4caf50"
            tooltip = "OK"
        
        mini_html = f"""
        <div style="
            width: 12px;
            height: 12px;
            background-color: {color};
            border-radius: 50%;
            display: inline-block;
            margin: 0 2px;
            cursor: pointer;
        " title="{self.bin_info.name}: {fill:.1f}% - {tooltip}"></div>
        """
        
        return mini_html


def create_bin_summary_cards(bins: List[Dict], use_container_width: bool = True):
    """
    Helper function to create a row of summary metric cards for bins
    
    Args:
        bins: List of dictionaries with bin data
        use_container_width: Whether to use full container width
    """
    
    # Create columns for each bin
    cols = st.columns(len(bins))
    
    for idx, (col, bin_data) in enumerate(zip(cols, bins)):
        with col:
            fill = bin_data.get('fill_percentage', 0)
            
            # Determine card color
            if fill >= 90:
                card_color = "#f44336"
            elif fill >= 80:
                card_color = "#ff9800"
            elif fill >= 60:
                card_color = "#ffc107"
            elif fill >= 30:
                card_color = "#4caf50"
            else:
                card_color = "#2196f3"
            
            # Create metric card
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #ffffff, #f8f9fa);
                border-radius: 10px;
                padding: 16px;
                text-align: center;
                border-top: 3px solid {card_color};
                box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            ">
                <div style="font-size: 13px; color: #666; margin-bottom: 8px;">
                    {bin_data.get('name', f'Bin {idx+1}')}
                </div>
                <div style="font-size: 28px; font-weight: bold; color: {card_color};">
                    {fill:.0f}%
                </div>
                <div style="font-size: 11px; color: #888; margin-top: 8px;">
                    {bin_data.get('status', 'Normal')}
                </div>
            </div>
            """, unsafe_allow_html=True)