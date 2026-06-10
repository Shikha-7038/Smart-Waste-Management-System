"""
Multiple Bins Simulation Module
Simulates a network of smart bins across a campus or city
"""

import sys
import os
import time
from datetime import datetime
import random
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.sensor_simulator import MultiBinSimulator
from app.data_logger import DataLogger

class CampusNetworkSimulator:
    """
    Simulates multiple bins in different locations across a campus/city
    """
    
    def __init__(self, num_bins=8):
        self.num_bins = num_bins
        self.simulator = MultiBinSimulator(num_bins)
        self.logger = DataLogger()
        
        # Define bin locations and types
        self.bin_locations = self._generate_bin_locations()
        
    def _generate_bin_locations(self):
        """Generate realistic bin locations and types"""
        locations = [
            {"name": "Main Building - Entrance", "type": "high_traffic", "collection_freq": "daily"},
            {"name": "Cafeteria - Food Court", "type": "high_traffic", "collection_freq": "daily"},
            {"name": "Library - Reading Area", "type": "medium_traffic", "collection_freq": "alternate"},
            {"name": "Sports Complex", "type": "medium_traffic", "collection_freq": "alternate"},
            {"name": "Dormitory A - Ground Floor", "type": "high_traffic", "collection_freq": "daily"},
            {"name": "Dormitory B - Ground Floor", "type": "high_traffic", "collection_freq": "daily"},
            {"name": "Academic Block - Wing A", "type": "medium_traffic", "collection_freq": "alternate"},
            {"name": "Parking Area - Main Gate", "type": "low_traffic", "collection_freq": "weekly"},
            {"name": "Student Center - Food Court", "type": "high_traffic", "collection_freq": "daily"},
            {"name": "Administration Building", "type": "low_traffic", "collection_freq": "weekly"},
        ]
        
        # Return first num_bins locations
        return locations[:self.num_bins]
    
    def get_traffic_factor(self, bin_type):
        """Get fill rate multiplier based on traffic type"""
        factors = {
            "high_traffic": 1.5,
            "medium_traffic": 1.0,
            "low_traffic": 0.5
        }
        return factors.get(bin_type, 1.0)
    
    def run_campus_simulation(self, duration_minutes=10, update_interval=5):
        """
        Run campus-wide simulation
        
        Args:
            duration_minutes: How long to run simulation (minutes)
            update_interval: Seconds between updates
        """
        print("\n" + "="*70)
        print("🏢 CAMPUS-WIDE SMART WASTE MONITORING SIMULATION")
        print("="*70)
        
        print(f"\n📍 Campus Configuration:")
        print(f"   Total Bins: {self.num_bins}")
        print(f"   Simulation Duration: {duration_minutes} minutes")
        print(f"   Update Interval: {update_interval} seconds")
        
        print(f"\n📍 Bin Locations:")
        for idx, loc in enumerate(self.bin_locations):
            print(f"   Bin_{idx+1}: {loc['name']:35s} ({loc['type']})")
        
        print(f"\n🚀 Starting campus monitoring...\n")
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        iteration = 0
        
        all_readings = []
        
        try:
            while time.time() < end_time:
                iteration += 1
                
                # Clear screen for better display (optional)
                # os.system('cls' if os.name == 'nt' else 'clear')
                
                print(f"\n{'='*70}")
                print(f"📊 CAMPUS STATUS UPDATE #{iteration} - {datetime.now().strftime('%H:%M:%S')}")
                print(f"{'='*70}")
                
                # Get readings from all bins
                readings = self.simulator.read_all_bins()
                
                # Update fill levels based on traffic patterns
                self._update_fill_levels()
                
                # Display bin statuses
                alert_count = 0
                high_alert_bins = []
                
                for idx, (bin_id, reading) in enumerate(readings.items()):
                    fill = reading['fill_percentage']
                    location = self.bin_locations[idx]
                    
                    # Create visual bar
                    bar_length = int(fill / 5)
                    bar = "█" * bar_length + "░" * (20 - bar_length)
                    
                    # Determine indicator based on fill level
                    if fill >= 90:
                        indicator = "🔴 CRITICAL"
                        alert_count += 1
                        high_alert_bins.append(bin_id)
                    elif fill >= 80:
                        indicator = "🟡 ALERT"
                        alert_count += 1
                        high_alert_bins.append(bin_id)
                    elif fill >= 60:
                        indicator = "🟠 HIGH"
                    elif fill >= 30:
                        indicator = "🟢 MEDIUM"
                    else:
                        indicator = "🔵 LOW"
                    
                    print(f"{indicator:11s} {bin_id:8s} | {bar:20s} | {fill:5.1f}% | {location['name'][:25]}")
                    
                    # Log reading
                    self.logger.log_reading(reading)
                    
                    # Trigger alert if needed
                    if fill >= 80:
                        alert_msg = f"{bin_id} at {location['name']} is {fill:.1f}% full!"
                        print(f"             🔔 ALERT: {alert_msg}")
                        self.logger.log_alert(bin_id, fill, alert_msg)
                    
                    all_readings.append(reading)
                
                # Display campus summary
                print(f"\n{'─'*70}")
                print(f"📈 CAMPUS SUMMARY:")
                print(f"   Active Alerts: {alert_count}")
                print(f"   Average Fill: {sum(r['fill_percentage'] for r in readings.values()) / len(readings):.1f}%")
                
                if high_alert_bins:
                    print(f"\n🚨 URGENT: Collection needed for {', '.join(high_alert_bins)}")
                
                # Generate recommendations
                recommendations = self._generate_recommendations(readings)
                print(f"\n💡 RECOMMENDATIONS:")
                for rec in recommendations:
                    print(f"   • {rec}")
                
                # Wait for next update
                time.sleep(update_interval)
                
        except KeyboardInterrupt:
            print("\n\n⏸️ Campus simulation stopped by user")
        
        # Generate final report
        self._generate_campus_report(all_readings)
    
    def _update_fill_levels(self):
        """Update fill levels based on traffic patterns and time of day"""
        hour = datetime.now().hour
        
        for idx, (bin_id, sensor) in enumerate(self.simulator.bins.items()):
            location = self.bin_locations[idx]
            traffic_factor = self.get_traffic_factor(location['type'])
            
            # Determine fill rate based on time and traffic
            if 6 <= hour <= 9:  # Morning - collection/emptying
                rate_change = -random.uniform(0, 5) * traffic_factor
            elif 9 <= hour <= 17:  # Daytime - filling
                rate_change = random.uniform(2, 8) * traffic_factor
            elif 17 <= hour <= 22:  # Evening - peak filling
                rate_change = random.uniform(5, 12) * traffic_factor
            else:  # Night - minimal
                rate_change = random.uniform(0, 2) * traffic_factor
            
            current_fill = sensor.current_fill_percentage
            new_fill = current_fill + rate_change
            new_fill = max(0, min(100, new_fill))
            
            sensor.set_fill_level(new_fill)
    
    def _generate_recommendations(self, readings):
        """Generate actionable recommendations"""
        recommendations = []
        
        # Calculate average fill
        avg_fill = sum(r['fill_percentage'] for r in readings.values()) / len(readings)
        
        # Count bins by urgency
        urgent = sum(1 for r in readings.values() if r['fill_percentage'] >= 90)
        warning = sum(1 for r in readings.values() if 80 <= r['fill_percentage'] < 90)
        
        if urgent > 0:
            recommendations.append(f"🚨 IMMEDIATE: {urgent} bins critically full - dispatch collection team")
        
        if warning > 0:
            recommendations.append(f"⚠️ URGENT: {warning} bins near capacity - schedule today")
        
        if avg_fill > 60:
            recommendations.append(f"📊 Campus average fill at {avg_fill:.1f}% - consider increasing collection frequency")
        
        # Time-based recommendations
        hour = datetime.now().hour
        if 17 <= hour <= 20 and avg_fill > 50:
            recommendations.append("🌙 Evening peak hour - monitor bins near food courts")
        
        if 6 <= hour <= 8:
            recommendations.append("🌅 Morning collection recommended - current fill levels at daily low")
        
        if not recommendations:
            recommendations.append("✅ All bins at acceptable levels. Continue regular monitoring.")
        
        # Add cost saving tip
        recommendations.append(f"💰 Optimized collection can reduce fuel costs by 25-35%")
        
        return recommendations[:5]  # Return top 5 recommendations
    
    def _generate_campus_report(self, all_readings):
        """Generate comprehensive campus report"""
        if not all_readings:
            return
        
        print("\n" + "="*70)
        print("📊 CAMPUS SIMULATION FINAL REPORT")
        print("="*70)
        
        # Convert to DataFrame
        df = pd.DataFrame(all_readings)
        
        # Overall statistics
        print(f"\n📈 OVERALL STATISTICS:")
        print(f"   Total Readings: {len(df)}")
        print(f"   Average Fill: {df['fill_percentage'].mean():.1f}%")
        print(f"   Maximum Fill: {df['fill_percentage'].max():.1f}%")
        print(f"   Minimum Fill: {df['fill_percentage'].min():.1f}%")
        
        # Alerts summary
        alerts = df[df['alert_triggered'] == True]
        print(f"\n⚠️ ALERT SUMMARY:")
        print(f"   Total Alerts: {len(alerts)}")
        if not alerts.empty:
            print(f"   Alert Rate: {len(alerts)/len(df)*100:.1f}% of readings")
        
        # Bin-wise statistics
        print(f"\n🗑️ BIN-WISE BREAKDOWN:")
        for idx, loc in enumerate(self.bin_locations):
            bin_id = f"Bin_{idx+1}"
            bin_data = df[df['bin_id'] == bin_id]
            if not bin_data.empty:
                avg = bin_data['fill_percentage'].mean()
                max_fill = bin_data['fill_percentage'].max()
                alert_count = len(bin_data[bin_data['alert_triggered'] == True])
                
                print(f"   {bin_id:8s} | {loc['name'][:25]:25s} | Avg: {avg:5.1f}% | Max: {max_fill:5.1f}% | Alerts: {alert_count}")
        
        # Cost savings calculation
        print(f"\n💰 COST SAVINGS ANALYSIS:")
        estimated_collections = 30  # Monthly collections with fixed schedule
        optimized_collections = int(estimated_collections * (1 - avg_fill/100))
        savings = (estimated_collections - optimized_collections) * 50  # $50 per collection
        
        print(f"   Fixed Schedule Collections: {estimated_collections}/month")
        print(f"   Optimized Collections: {optimized_collections}/month")
        print(f"   Estimated Monthly Savings: ${savings}")
        print(f"   Annual Savings: ${savings * 12}")
        
        # Generate PDF report
        report_path = self.logger.generate_pdf_report("Campus_Simulation", all_readings)
        print(f"\n📄 Detailed report saved: {report_path}")

class SmartCitySimulator:
    """
    Advanced simulation for city-wide smart waste management
    """
    
    def __init__(self, num_zones=3, bins_per_zone=5):
        self.num_zones = num_zones
        self.bins_per_zone = bins_per_zone
        self.total_bins = num_zones * bins_per_zone
        
        # Create zone-based simulators
        self.zones = {}
        for zone in range(num_zones):
            zone_name = f"Zone_{zone + 1}"
            self.zones[zone_name] = CampusNetworkSimulator(bins_per_zone)
        
        self.logger = DataLogger()
    
    def run_city_simulation(self, duration_minutes=5):
        """Run city-wide simulation across multiple zones"""
        print("\n" + "="*70)
        print("🏙️ SMART CITY - CITY-WIDE WASTE MANAGEMENT SIMULATION")
        print("="*70)
        
        print(f"\n🏙️ City Configuration:")
        print(f"   Zones: {self.num_zones}")
        print(f"   Bins per Zone: {self.bins_per_zone}")
        print(f"   Total Bins: {self.total_bins}")
        
        print(f"\n📍 Zones:")
        for zone_name in self.zones.keys():
            print(f"   • {zone_name}")
        
        print(f"\n🚀 Starting city-wide monitoring...\n")
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        
        try:
            while time.time() < end_time:
                print(f"\n{'='*70}")
                print(f"🌆 CITY STATUS - {datetime.now().strftime('%H:%M:%S')}")
                print(f"{'='*70}")
                
                zone_summaries = []
                total_alerts = 0
                
                for zone_name, zone_sim in self.zones.items():
                    # Get zone readings
                    readings = zone_sim.simulator.read_all_bins()
                    
                    # Calculate zone metrics
                    avg_fill = sum(r['fill_percentage'] for r in readings.values()) / len(readings)
                    zone_alerts = sum(1 for r in readings.values() if r['fill_percentage'] >= 80)
                    total_alerts += zone_alerts
                    
                    # Visual indicator
                    if avg_fill >= 70:
                        zone_status = "🔴 HIGH"
                    elif avg_fill >= 40:
                        zone_status = "🟡 MEDIUM"
                    else:
                        zone_status = "🟢 LOW"
                    
                    print(f"\n{zone_status} {zone_name}:")
                    print(f"   Avg Fill: {avg_fill:.1f}% | Alerts: {zone_alerts}")
                    
                    zone_summaries.append({
                        'zone': zone_name,
                        'avg_fill': avg_fill,
                        'alerts': zone_alerts
                    })
                
                # City-wide summary
                city_avg = sum(z['avg_fill'] for z in zone_summaries) / len(zone_summaries)
                
                print(f"\n{'─'*70}")
                print(f"🌆 CITY-WIDE SUMMARY:")
                print(f"   Average Fill: {city_avg:.1f}%")
                print(f"   Total Active Alerts: {total_alerts}")
                
                # Dispatch recommendations
                if total_alerts > 10:
                    print(f"\n🚨 CRITICAL: Dispatch collection teams city-wide")
                elif total_alerts > 5:
                    print(f"\n⚠️ Priority zones: {', '.join(z['zone'] for z in zone_summaries if z['alerts'] > 2)}")
                else:
                    print(f"\n✅ City status nominal - continue monitoring")
                
                time.sleep(10)  # Update every 10 seconds
                
        except KeyboardInterrupt:
            print("\n\n⏸️ City simulation stopped")
        
        print("\n✅ City simulation complete!")

# Main execution
if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║     🏢 MULTIPLE BINS & CAMPUS SIMULATION MODULE              ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    print("Select Simulation Type:")
    print("   [1] Campus Simulation (8 bins)")
    print("   [2] Smart City Simulation (3 zones, 5 bins each)")
    print("   [3] Quick Test (2 bins, 1 minute)")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == '1':
        sim = CampusNetworkSimulator(num_bins=8)
        duration = input("Duration in minutes (default 10): ")
        duration = int(duration) if duration else 10
        sim.run_campus_simulation(duration_minutes=duration)
    elif choice == '2':
        sim = SmartCitySimulator(num_zones=3, bins_per_zone=5)
        duration = input("Duration in minutes (default 5): ")
        duration = int(duration) if duration else 5
        sim.run_city_simulation(duration_minutes=duration)
    elif choice == '3':
        sim = CampusNetworkSimulator(num_bins=2)
        sim.run_campus_simulation(duration_minutes=1, update_interval=2)
    else:
        print("Invalid choice!")