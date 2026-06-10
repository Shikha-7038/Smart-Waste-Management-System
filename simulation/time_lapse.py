"""
Time-Lapse Simulation Module
Simulates bin filling over extended periods (24 hours, week, etc.)
"""

import sys
import os
import time
from datetime import datetime, timedelta
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.bin_monitor import BinMonitor
from app.data_logger import DataLogger

class TimeLapseSimulator:
    """
    Simulates bin filling over time with realistic patterns
    """
    
    def __init__(self):
        self.monitor = BinMonitor()
        self.logger = DataLogger()
        
    def simulate_24_hours(self, speed_factor=3600):
        """
        Simulate 24 hours of bin activity
        
        Args:
            speed_factor: How many seconds of real time = 1 hour of simulation
                          (3600 = real-time, 60 = 60x faster, 1 = 3600x faster)
        """
        print("\n" + "="*60)
        print("⏰ TIME-LAPSE SIMULATION: 24 HOURS")
        print("="*60)
        
        # Define fill pattern for 24 hours (24 data points)
        # Hour 0-23: Fill percentage at each hour
        fill_pattern = self._generate_24hr_pattern()
        
        print(f"\n🎬 Starting 24-hour simulation (Speed: 1 hour = {speed_factor} seconds real-time)")
        print("Press Ctrl+C to stop early\n")
        
        readings = []
        
        try:
            for hour in range(24):
                fill_level = fill_pattern[hour]
                self.monitor.sensor.set_fill_level(fill_level)
                reading = self.monitor.get_current_reading()
                
                # Add simulated timestamp
                reading['simulated_hour'] = hour
                reading['simulated_time'] = f"{hour:02d}:00"
                
                readings.append(reading)
                
                # Log to CSV
                self.logger.log_reading(reading)
                
                # Display progress
                bar_length = int(fill_level / 5)
                bar = "█" * bar_length + "░" * (20 - bar_length)
                
                # Determine emoji based on time of day
                if 6 <= hour <= 9:
                    time_icon = "🌅"  # Morning
                elif 12 <= hour <= 13:
                    time_icon = "🍽️"  # Lunch
                elif 17 <= hour <= 20:
                    time_icon = "🌙"  # Evening
                elif 22 <= hour or hour <= 5:
                    time_icon = "💤"  # Night
                else:
                    time_icon = "📊"  # Regular
                
                alert_icon = "⚠️" if reading['alert_triggered'] else "  "
                
                print(f"{time_icon} {hour:02d}:00 | {bar:20s} | {fill_level:5.1f}% | {reading['status']:6s} {alert_icon}")
                
                if reading['alert_triggered']:
                    print(f"   🔔 {reading['alert_message']}")
                    self.logger.log_alert(reading['bin_id'], fill_level, reading['alert_message'])
                
                # Wait for speed_factor seconds (simulate 1 hour)
                time.sleep(speed_factor)
            
            # Generate summary
            self._generate_24hr_summary(readings)
            
        except KeyboardInterrupt:
            print("\n\n⏸️ Simulation paused by user")
            self._generate_24hr_summary(readings)
    
    def _generate_24hr_pattern(self):
        """
        Generate realistic fill pattern for 24 hours
        Based on typical human activity patterns
        """
        pattern = []
        
        for hour in range(24):
            if hour == 0:  # Midnight
                fill = 5
            elif 1 <= hour <= 5:  # Late night - minimal activity
                fill = 5 + (hour - 1) * 0.5
            elif 6 <= hour <= 8:  # Morning rush - emptying (collection)
                fill = max(0, 15 - (hour - 6) * 5)
            elif 9 <= hour <= 11:  # Late morning - gradual filling
                fill = 10 + (hour - 9) * 5
            elif 12 <= hour <= 13:  # Lunch peak
                fill = 30 + (hour - 11) * 15
            elif 14 <= hour <= 16:  # Afternoon - steady
                fill = 50 + (hour - 13) * 5
            elif 17 <= hour <= 19:  # Evening peak
                fill = 65 + (hour - 16) * 10
            elif 20 <= hour <= 22:  # Late evening
                fill = 85 + (hour - 19) * 3
            else:  # 23 - Night activity
                fill = 92
            
            # Ensure within bounds
            fill = min(100, max(0, fill))
            pattern.append(fill)
        
        return pattern
    
    def _generate_24hr_summary(self, readings):
        """Generate summary of 24-hour simulation"""
        if not readings:
            return
        
        print("\n" + "="*60)
        print("📊 24-HOUR SIMULATION SUMMARY")
        print("="*60)
        
        # Calculate statistics
        fills = [r['fill_percentage'] for r in readings]
        alerts = [r for r in readings if r['alert_triggered']]
        
        print(f"\n📈 Statistics:")
        print(f"   Total Readings: {len(readings)}")
        print(f"   Average Fill: {sum(fills)/len(fills):.1f}%")
        print(f"   Maximum Fill: {max(fills):.1f}%")
        print(f"   Minimum Fill: {min(fills):.1f}%")
        print(f"   Alerts Triggered: {len(alerts)}")
        
        # Find peak times
        peak_hour = fills.index(max(fills))
        print(f"\n⏰ Peak Fill Time: {peak_hour:02d}:00 ({max(fills):.1f}%)")
        
        # Find when alert first triggered
        if alerts:
            first_alert_hour = alerts[0]['simulated_hour']
            print(f"⚠️ First Alert: {first_alert_hour:02d}:00")
        
        # Recommendations
        print(f"\n💡 Recommendations:")
        if max(fills) > 80:
            print(f"   • Schedule collection before {peak_hour-1:02d}:00 to prevent overflow")
        if len(alerts) > 3:
            print(f"   • Increase collection frequency during peak hours (17:00-22:00)")
        if min(fills) < 10:
            print(f"   • Morning collection (06:00-08:00) is effective - fill levels lowest")
        
        # Generate report
        report_path = self.logger.generate_pdf_report("24_Hour_Simulation", readings)
        print(f"\n📄 Report generated: {report_path}")
    
    def simulate_weekly_pattern(self, speed_factor=3600):
        """
        Simulate 7 days of bin activity
        
        Args:
            speed_factor: Seconds per simulated hour
        """
        print("\n" + "="*60)
        print("📅 WEEKLY SIMULATION: 7 DAYS")
        print("="*60)
        
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        # Different patterns for weekdays vs weekends
        weekday_pattern = self._generate_24hr_pattern()
        weekend_pattern = self._generate_weekend_pattern()
        
        all_readings = []
        
        print(f"\n🎬 Starting 7-day simulation (Speed: 1 day = {speed_factor*24} seconds real-time)")
        print("Press Ctrl+C to stop early\n")
        
        try:
            for day_idx, day_name in enumerate(days):
                print(f"\n{'='*60}")
                print(f"📆 {day_name}")
                print(f"{'='*60}")
                
                # Choose pattern based on day
                if day_name in ['Saturday', 'Sunday']:
                    pattern = weekend_pattern
                else:
                    pattern = weekday_pattern
                
                for hour in range(24):
                    fill_level = pattern[hour]
                    self.monitor.sensor.set_fill_level(fill_level)
                    reading = self.monitor.get_current_reading()
                    
                    reading['day'] = day_name
                    reading['hour'] = hour
                    reading['simulated_time'] = f"{day_name} {hour:02d}:00"
                    
                    all_readings.append(reading)
                    
                    # Log to CSV
                    self.logger.log_reading(reading)
                    
                    # Display every 3 hours for brevity
                    if hour % 3 == 0:
                        alert_icon = "⚠️" if reading['alert_triggered'] else "  "
                        print(f"   {hour:02d}:00 → {fill_level:5.1f}% | {reading['status']:6s} {alert_icon}")
                    
                    if reading['alert_triggered']:
                        self.logger.log_alert(reading['bin_id'], fill_level, 
                                             f"{day_name} {hour:02d}:00 - {reading['alert_message']}")
                    
                    time.sleep(speed_factor / 24)  # Distribute across hours
            
            self._generate_weekly_summary(all_readings, days)
            
        except KeyboardInterrupt:
            print("\n\n⏸️ Simulation paused")
            self._generate_weekly_summary(all_readings, days)
    
    def _generate_weekend_pattern(self):
        """Generate fill pattern for weekends (different from weekdays)"""
        pattern = []
        
        for hour in range(24):
            if hour <= 8:  # Weekend sleep in
                fill = 2
            elif 9 <= hour <= 11:  # Late morning activity
                fill = 15 + (hour - 8) * 8
            elif 12 <= hour <= 14:  # Lunch
                fill = 35 + (hour - 11) * 10
            elif 15 <= hour <= 17:  # Afternoon
                fill = 55 + (hour - 14) * 5
            elif 18 <= hour <= 22:  # Evening peak (higher on weekends)
                fill = 70 + (hour - 17) * 8
            else:
                fill = 90
            
            fill = min(100, max(0, fill))
            pattern.append(fill)
        
        return pattern
    
    def _generate_weekly_summary(self, readings, days):
        """Generate weekly simulation summary"""
        if not readings:
            return
        
        print("\n" + "="*60)
        print("📊 WEEKLY SIMULATION SUMMARY")
        print("="*60)
        
        # Convert to DataFrame for analysis
        df = pd.DataFrame(readings)
        
        # Daily averages
        print(f"\n📈 Daily Average Fill Levels:")
        for day in days:
            day_data = df[df['day'] == day]
            if not day_data.empty:
                avg_fill = day_data['fill_percentage'].mean()
                max_fill = day_data['fill_percentage'].max()
                bar = "█" * int(avg_fill / 5)
                print(f"   {day:10s} | {bar:20s} | {avg_fill:5.1f}% (peak: {max_fill:.1f}%)")
        
        # Peak day analysis
        day_avgs = df.groupby('day')['fill_percentage'].mean()
        peak_day = day_avgs.idxmax()
        print(f"\n📊 Peak Day: {peak_day} ({day_avgs.max():.1f}% average fill)")
        
        # Alert summary
        alerts = df[df['alert_triggered'] == True]
        print(f"\n⚠️ Total Alerts: {len(alerts)}")
        
        if not alerts.empty:
            alert_by_day = alerts.groupby('day').size()
            print(f"\n   Alerts by day:")
            for day, count in alert_by_day.items():
                print(f"   • {day}: {count} alerts")
        
        # Generate report
        report_path = self.logger.generate_pdf_report("Weekly_Simulation", readings)
        print(f"\n📄 Weekly report generated: {report_path}")

class PredictiveSimulator:
    """
    Simulates future fill patterns based on historical data
    """
    
    def __init__(self):
        self.monitor = BinMonitor()
        self.logger = DataLogger()
    
    def predict_time_to_full(self, current_fill, fill_rate_per_hour):
        """
        Predict when bin will reach alert threshold
        
        Args:
            current_fill: Current fill percentage
            fill_rate_per_hour: Rate of filling (% per hour)
        
        Returns:
            dict: Prediction details
        """
        alert_threshold = 80
        
        if current_fill >= alert_threshold:
            return {
                'hours_until_alert': 0,
                'recommendation': 'IMMEDIATE COLLECTION NEEDED',
                'urgency': 'critical'
            }
        
        hours_needed = (alert_threshold - current_fill) / fill_rate_per_hour
        
        if hours_needed <= 2:
            urgency = 'high'
            recommendation = 'Schedule collection within 2 hours'
        elif hours_needed <= 8:
            urgency = 'medium'
            recommendation = 'Plan collection for today'
        else:
            urgency = 'low'
            recommendation = 'Monitor regularly, collection not urgent'
        
        return {
            'hours_until_alert': hours_needed,
            'estimated_time': f"{hours_needed:.1f} hours",
            'urgency': urgency,
            'recommendation': recommendation
        }
    
    def simulate_future_scenario(self, days=3):
        """
        Simulate future fill levels based on current trend
        
        Args:
            days: Number of days to predict
        """
        print("\n" + "="*60)
        print("🔮 PREDICTIVE SIMULATION")
        print("="*60)
        
        # Get current fill level
        current = self.monitor.get_current_reading()
        current_fill = current['fill_percentage']
        
        print(f"\n📊 Current Status:")
        print(f"   Fill Level: {current_fill:.1f}%")
        print(f"   Status: {current['status']}")
        
        # Estimate fill rate (based on time of day)
        hour = datetime.now().hour
        if 6 <= hour <= 9:  # Morning - emptying
            fill_rate = -5
        elif 9 <= hour <= 17:  # Daytime - filling
            fill_rate = 8
        elif 17 <= hour <= 22:  # Evening - peak filling
            fill_rate = 12
        else:  # Night - slow
            fill_rate = 2
        
        print(f"\n📈 Estimated Fill Rate: {fill_rate:.1f}%/hour")
        
        # Generate predictions
        print(f"\n🔮 Predictions for next {days} days:")
        print("-"*40)
        
        predictions = []
        current_hour = hour
        current_day_fill = current_fill
        
        for day in range(days):
            day_predictions = []
            for hour_offset in range(24):
                # Adjust fill rate based on hour
                pred_hour = (current_hour + hour_offset) % 24
                
                if 6 <= pred_hour <= 9:
                    rate = -3
                elif 9 <= pred_hour <= 17:
                    rate = 8
                elif 17 <= pred_hour <= 22:
                    rate = 12
                else:
                    rate = 2
                
                current_day_fill += rate
                current_day_fill = max(0, min(100, current_day_fill))
                
                day_predictions.append({
                    'day': day + 1,
                    'hour': pred_hour,
                    'fill': current_day_fill
                })
            
            # Show daily summary
            day_fills = [p['fill'] for p in day_predictions]
            max_fill = max(day_fills)
            alert_time = next((p for p in day_predictions if p['fill'] >= 80), None)
            
            print(f"\n📆 Day {day + 1}:")
            print(f"   Max Fill: {max_fill:.1f}%")
            if alert_time:
                print(f"   ⚠️ Alert at: {alert_time['hour']:02d}:00")
            else:
                print(f"   ✅ No alert expected")
        
        # Generate prediction report
        report_path = self.logger.generate_pdf_report("Predictive_Analysis")
        print(f"\n📄 Prediction report: {report_path}")

# Main execution
if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║     ⏰ TIME-LAPSE & PREDICTIVE SIMULATION MODULE            ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    print("Select Simulation Type:")
    print("   [1] 24-Hour Simulation")
    print("   [2] Weekly Simulation (7 Days)")
    print("   [3] Predictive Analysis (Future Prediction)")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    simulator = TimeLapseSimulator()
    predictor = PredictiveSimulator()
    
    if choice == '1':
        speed = input("Speed factor (1=real-time, 60=60x faster, default 60): ")
        speed = int(speed) if speed else 60
        simulator.simulate_24_hours(speed_factor=speed)
    elif choice == '2':
        speed = input("Speed factor (1=real-time, default 3600 for 1 day=1 hour): ")
        speed = int(speed) if speed else 3600
        simulator.simulate_weekly_pattern(speed_factor=speed)
    elif choice == '3':
        days = input("Days to predict (default 3): ")
        days = int(days) if days else 3
        predictor.simulate_future_scenario(days=days)
    else:
        print("Invalid choice!")