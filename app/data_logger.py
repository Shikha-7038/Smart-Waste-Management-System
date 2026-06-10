"""
Data Logger Module
Handles CSV logging, PDF report generation, and data export
"""

import csv
import os
from datetime import datetime
from typing import List, Dict
import pandas as pd
from fpdf import FPDF
import yaml
import codecs

class DataLogger:
    """
    Handles all data persistence operations
    """
    
    def __init__(self, config_path='config.yaml'):
        with open(config_path, 'r') as file:
            self.config = yaml.safe_load(file)
        
        self.csv_path = self.config['logging']['csv_filename']
        self.alerts_path = self.config['logging']['alerts_filename']
        self.reports_folder = self.config['logging']['reports_folder']
        
        # Create directories if they don't exist
        os.makedirs(os.path.dirname(self.csv_path), exist_ok=True)
        os.makedirs(os.path.dirname(self.alerts_path), exist_ok=True)
        os.makedirs(self.reports_folder, exist_ok=True)
        
        # Initialize CSV files with headers if they don't exist
        self._init_csv_files()
    
    def _init_csv_files(self):
        """Initialize CSV files with headers using UTF-8 encoding"""
        # Main log file - use UTF-8 with BOM for Excel compatibility
        if not os.path.exists(self.csv_path):
            with codecs.open(self.csv_path, 'w', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['timestamp', 'bin_id', 'distance_cm', 'fill_percentage', 
                               'status', 'alert_triggered', 'alert_message'])
        
        # Alerts log file
        if not os.path.exists(self.alerts_path):
            with codecs.open(self.alerts_path, 'w', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['timestamp', 'bin_id', 'fill_percentage', 'message'])
    
    def log_reading(self, reading: Dict):
        """
        Log a single sensor reading to CSV
        
        Args:
            reading: Dictionary containing reading data
        """
        # Clean alert message - remove emojis if needed
        alert_msg = reading.get('alert_message', '')
        if alert_msg:
            # Remove emojis and special characters for CSV compatibility
            alert_msg = self._clean_text(alert_msg)
        
        with codecs.open(self.csv_path, 'a', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow([
                reading['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                reading.get('bin_id', 'Unknown'),
                reading['distance_cm'],
                reading['fill_percentage'],
                reading['status'],
                reading['alert_triggered'],
                alert_msg
            ])
    
    def log_alert(self, bin_id: str, fill_percentage: float, message: str):
        """
        Log alert to alerts CSV
        
        Args:
            bin_id: Bin identifier
            fill_percentage: Fill level that triggered alert
            message: Alert message
        """
        clean_message = self._clean_text(message)
        
        with codecs.open(self.alerts_path, 'a', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                bin_id,
                fill_percentage,
                clean_message
            ])
    
    def _clean_text(self, text):
        """Remove emojis and special characters for CSV compatibility"""
        if not text:
            return ""
        
        # Remove common emojis and special symbols
        import re
        # Remove emoji ranges
        emoji_pattern = re.compile(
            "["
            u"\U0001F600-\U0001F64F"  # emoticons
            u"\U0001F300-\U0001F5FF"  # symbols & pictographs
            u"\U0001F680-\U0001F6FF"  # transport & map symbols
            u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
            u"\U00002702-\U000027B0"
            u"\U000024C2-\U0001F251"
            u"\u2705"  # checkmark
            u"\u274C"  # cross mark
            u"\u2757"  # exclamation
            u"\u26A0"  # warning
            u"\u23F0"  # alarm clock
            "]+",
            flags=re.UNICODE
        )
        
        clean_text = emoji_pattern.sub('', text)
        # Replace any remaining problematic characters
        clean_text = clean_text.replace('⚠️', '[ALERT]')
        clean_text = clean_text.replace('✅', '[OK]')
        clean_text = clean_text.replace('🔔', '[NOTIFICATION]')
        clean_text = clean_text.replace('📈', '[STATS]')
        
        return clean_text.strip()
    
    def get_all_readings(self) -> pd.DataFrame:
        """
        Load all readings into pandas DataFrame
        
        Returns:
            DataFrame with all readings
        """
        if os.path.exists(self.csv_path):
            return pd.read_csv(self.csv_path, encoding='utf-8-sig')
        return pd.DataFrame()
    
    def get_alerts(self) -> pd.DataFrame:
        """
        Load all alerts into pandas DataFrame
        
        Returns:
            DataFrame with all alerts
        """
        if os.path.exists(self.alerts_path):
            return pd.read_csv(self.alerts_path, encoding='utf-8-sig')
        return pd.DataFrame()
    
    def generate_pdf_report(self, bin_id: str = "All", readings: List[Dict] = None) -> str:
        """
        Generate PDF report for waste monitoring
        
        Args:
            bin_id: Specific bin or "All"
            readings: List of readings to include
            
        Returns:
            Path to generated PDF file
        """
        if readings is None:
            df = self.get_all_readings()
            if bin_id != "All":
                df = df[df['bin_id'] == bin_id]
            readings = df.to_dict('records')
        
        # Create PDF
        pdf = FPDF()
        pdf.add_page()
        
        # Add Unicode font support
        try:
            # Download and add a Unicode font (DejaVu)
            import urllib.request
            import os
            
            font_path = "dejavu-sans.zip"
            if not os.path.exists("dejavu-sans"):
                # Use built-in font for simplicity
                pdf.set_font("Arial", size=10)
        except:
            pdf.set_font("Arial", size=10)
        
        # Title
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, "Smart Waste Management Report", 0, 1, "C")
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 0, 1, "C")
        pdf.ln(10)
        
        # Report info
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 10, f"Bin: {bin_id}", 0, 1)
        pdf.set_font("Arial", "", 10)
        
        if readings:
            # Calculate statistics
            fills = [float(r['fill_percentage']) for r in readings if 'fill_percentage' in r]
            if fills:
                avg_fill = sum(fills) / len(fills)
                max_fill = max(fills)
                min_fill = min(fills)
                
                # Statistics section
                pdf.set_font("Arial", "B", 11)
                pdf.cell(0, 8, "Statistics Summary", 0, 1)
                pdf.set_font("Arial", "", 10)
                pdf.cell(90, 6, f"Total Readings: {len(readings)}", 0, 0)
                pdf.cell(90, 6, f"Average Fill: {avg_fill:.1f}%", 0, 1)
                pdf.cell(90, 6, f"Maximum Fill: {max_fill:.1f}%", 0, 0)
                pdf.cell(90, 6, f"Minimum Fill: {min_fill:.1f}%", 0, 1)
                pdf.ln(5)
                
                # Alert summary
                alerts = [r for r in readings if r.get('alert_triggered') == True]
                pdf.set_font("Arial", "B", 11)
                pdf.cell(0, 8, f"Alert Summary: {len(alerts)} Alerts Triggered", 0, 1)
                pdf.set_font("Arial", "", 10)
                
                for i, alert in enumerate(alerts[:10]):  # Show last 10 alerts
                    alert_msg = str(alert.get('alert_message', 'Alert'))[:50]
                    pdf.cell(0, 5, f"  - {alert.get('timestamp', 'N/A')}: {alert_msg}", 0, 1)
                
                if len(alerts) > 10:
                    pdf.cell(0, 5, f"  ... and {len(alerts) - 10} more alerts", 0, 1)
                
                pdf.ln(5)
                
                # Recommendations
                pdf.set_font("Arial", "B", 11)
                pdf.cell(0, 8, "Recommendations", 0, 1)
                pdf.set_font("Arial", "", 10)
                
                if max_fill >= 90:
                    pdf.cell(0, 5, "[IMMEDIATE] Some bins are critically full. Schedule immediate collection.", 0, 1)
                elif max_fill >= 70:
                    pdf.cell(0, 5, "[URGENT] Plan collection routes for bins above 70% fill.", 0, 1)
                else:
                    pdf.cell(0, 5, "[OK] All bins at acceptable levels. Continue regular monitoring.", 0, 1)
                
                pdf.cell(0, 5, "Cost Savings: Dynamic collection can reduce fuel costs by 25-35%", 0, 1)
        
        # Save PDF
        filename = f"waste_report_{bin_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = os.path.join(self.reports_folder, filename)
        pdf.output(filepath)
        
        return filepath
    
    def export_to_excel(self, filename: str = None) -> str:
        """
        Export all data to Excel file
        
        Args:
            filename: Custom filename (optional)
            
        Returns:
            Path to generated Excel file
        """
        if filename is None:
            filename = f"waste_data_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        filepath = os.path.join(self.reports_folder, filename)
        
        # Get data
        readings_df = self.get_all_readings()
        alerts_df = self.get_alerts()
        
        # Create Excel writer
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            readings_df.to_excel(writer, sheet_name='Sensor Readings', index=False)
            alerts_df.to_excel(writer, sheet_name='Alerts', index=False)
            
            # Add summary sheet
            if not readings_df.empty:
                summary = pd.DataFrame({
                    'Metric': ['Total Readings', 'Average Fill %', 'Max Fill %', 'Min Fill %', 'Total Alerts'],
                    'Value': [
                        len(readings_df),
                        readings_df['fill_percentage'].mean(),
                        readings_df['fill_percentage'].max(),
                        readings_df['fill_percentage'].min(),
                        len(alerts_df)
                    ]
                })
                summary.to_excel(writer, sheet_name='Summary', index=False)
        
        return filepath
    
    def get_recent_readings(self, hours: int = 24) -> pd.DataFrame:
        """Get readings from last N hours"""
        df = self.get_all_readings()
        if df.empty:
            return df
        
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        cutoff = datetime.now() - pd.Timedelta(hours=hours)
        return df[df['timestamp'] >= cutoff]
    
    def clear_logs(self):
        """Clear all log files (careful!)"""
        if os.path.exists(self.csv_path):
            os.remove(self.csv_path)
        if os.path.exists(self.alerts_path):
            os.remove(self.alerts_path)
        self._init_csv_files()