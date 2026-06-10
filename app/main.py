"""
Smart Waste Management System - Main Entry Point
Run this file to start the complete simulation
"""

import time
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.bin_monitor import BinMonitor, CampusMonitor
from app.data_logger import DataLogger

def run_single_bin_simulation():
    """Run simulation for a single bin"""
    print("\n" + "="*60)
    print("SMART WASTE MANAGEMENT SYSTEM - SINGLE BIN SIMULATION")
    print("="*60)
    
    # Initialize components
    monitor = BinMonitor(bin_id="Main_Bin_001")
    logger = DataLogger()
    
    print(f"\nConfiguration:")
    print(f"   Bin Height: 30.0 cm")
    print(f"   Alert Threshold: {monitor.alert_threshold}%")
    print(f"   Reading Interval: 5 seconds")
    print(f"\nStarting monitoring... Press Ctrl+C to stop\n")
    
    try:
        reading_count = 0
        while True:
            # Get reading
            reading = monitor.get_current_reading()
            
            # Log to CSV
            logger.log_reading(reading)
            
            # Display in console (without emojis)
            status_indicator = "[ALERT]" if reading['alert_triggered'] else "[OK]"
            print(f"{status_indicator} [{reading_count+1}] {reading['timestamp'].strftime('%H:%M:%S')} | "
                  f"Distance: {reading['distance_cm']:5.1f}cm | "
                  f"Fill: {reading['fill_percentage']:5.1f}% | "
                  f"Status: {reading['status']}")
            
            if reading['alert_triggered']:
                print(f"   >>> {reading['alert_message']}")
                # Clean message before logging
                clean_msg = reading['alert_message'].replace('⚠️', '').replace('🔔', '')
                logger.log_alert(reading['bin_id'], reading['fill_percentage'], clean_msg)
            
            reading_count += 1
            
            # Show stats every 10 readings
            if reading_count % 10 == 0:
                stats = monitor.get_statistics()
                print(f"\n[STATISTICS] (after {reading_count} readings):")
                print(f"   Average Fill: {stats['avg_fill']:.1f}%")
                print(f"   Max Fill: {stats['max_fill']:.1f}%")
                print(f"   Alerts Triggered: {stats['alerts_triggered']}")
                print()
            
            # Wait before next reading
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n\nSimulation stopped by user")
        print_generation_summary(monitor, logger, reading_count)
        
def run_multi_bin_simulation():
    """Run simulation for multiple bins (campus scenario)"""
    print("\n" + "="*60)
    print("🏢 SMART WASTE MANAGEMENT - CAMPUS SIMULATION")
    print("="*60)
    
    # Initialize campus monitor
    campus = CampusMonitor(num_bins=5)
    logger = DataLogger()
    
    print(f"\n📊 Configuration:")
    print(f"   Number of Bins: 5")
    print(f"   Alert Threshold: 80%")
    print(f"   Reading Interval: 10 seconds")
    print(f"\n🚀 Starting campus monitoring... Press Ctrl+C to stop\n")
    
    try:
        reading_count = 0
        while True:
            # Get all readings
            all_data = campus.get_all_readings()
            stats = campus.get_summary_stats()
            
            # Clear screen for better display (optional)
            # os.system('cls' if os.name == 'nt' else 'clear')
            
            print(f"\n{'='*60}")
            print(f"📊 CAMPUS STATUS - {datetime.now().strftime('%H:%M:%S')}")
            print(f"{'='*60}")
            
            # Display each bin
            for bin_id, reading in all_data['readings'].items():
                fill = reading['fill_percentage']
                status = reading['status']
                
                # Create visual bar
                bar_length = int(fill / 5)
                bar = "█" * bar_length + "░" * (20 - bar_length)
                
                # Color indicator
                if fill >= 90:
                    indicator = "🔴"
                elif fill >= 70:
                    indicator = "🟡"
                else:
                    indicator = "🟢"
                
                print(f"{indicator} {bin_id:12s} | {bar:20s} | {fill:5.1f}% | {status}")
                
                # Log each reading
                logger.log_reading(reading)
                if reading['alert_triggered']:
                    logger.log_alert(bin_id, fill, reading['alert_message'])
            
            # Display summary
            print(f"\n{'─'*60}")
            print(f"📈 CAMPUS SUMMARY:")
            print(f"   Average Fill: {stats['campus_avg_fill']:.1f}%")
            print(f"   Active Alerts: {all_data['alert_count']}")
            print(f"   Bins Needing Attention: {stats['bins_with_alerts']}")
            
            # Show recommendations
            recommendations = campus.get_recommendations()
            print(f"\n💡 RECOMMENDATION:")
            print(f"   {recommendations['optimization_suggestion']}")
            
            reading_count += 1
            
            # Generate periodic report
            if reading_count % 6 == 0:  # Every minute (6 * 10 seconds)
                report_path = logger.generate_pdf_report("Campus", None)
                print(f"\n📄 Report generated: {report_path}")
            
            time.sleep(10)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Campus simulation stopped")
        print_generation_summary(campus, logger, reading_count, multi=True)

def run_test_scenarios():
    """Run predefined test scenarios"""
    print("\n" + "="*60)
    print("🧪 SMART WASTE MANAGEMENT - TEST SCENARIOS")
    print("="*60)
    
    monitor = BinMonitor("Test_Bin")
    logger = DataLogger()
    
    scenarios = [
        ("Empty Bin", 0),
        ("Quarter Full", 25),
        ("Half Full", 50),
        ("Three Quarter Full", 75),
        ("Nearly Full (Alert Expected)", 85),
        ("Full Bin", 95),
        ("Overfilled", 100)
    ]
    
    print("\nRunning test scenarios:\n")
    
    for scenario_name, fill_level in scenarios:
        print(f"📍 Testing: {scenario_name}")
        
        # Set manual fill level
        monitor.sensor.set_fill_level(fill_level)
        
        # Get reading
        reading = monitor.get_current_reading()
        
        # Log
        logger.log_reading(reading)
        
        # Display
        print(f"   Distance: {reading['distance_cm']:.1f}cm")
        print(f"   Fill: {reading['fill_percentage']:.1f}%")
        print(f"   Status: {reading['status']}")
        
        if reading['alert_triggered']:
            print(f"   ⚠️ {reading['alert_message']}")
            logger.log_alert(reading['bin_id'], reading['fill_percentage'], reading['alert_message'])
        
        print()
        time.sleep(2)
    
    # Generate test report
    report_path = logger.generate_pdf_report("Test_Bin")
    print(f"\n📄 Test report generated: {report_path}")
    
    # Export to Excel
    excel_path = logger.export_to_excel("test_export.xlsx")
    print(f"📊 Excel export generated: {excel_path}")
    
    print("\n✅ All test scenarios completed!")

def print_generation_summary(monitor, logger, reading_count, multi=False):
    """Print summary of generated outputs"""
    print("\n" + "="*60)
    print("📋 SIMULATION SUMMARY")
    print("="*60)
    
    if not multi:
        stats = monitor.get_statistics()
        print(f"\n📊 Statistics:")
        print(f"   Total Readings: {reading_count}")
        print(f"   Average Fill: {stats['avg_fill']:.1f}%")
        print(f"   Alerts Triggered: {stats['alerts_triggered']}")
    
    print(f"\n📁 Generated Files:")
    print(f"   ✓ CSV Log: {logger.csv_path}")
    print(f"   ✓ Alerts Log: {logger.alerts_path}")
    
    # Check for reports
    if os.path.exists(logger.reports_folder):
        reports = os.listdir(logger.reports_folder)
        if reports:
            print(f"   ✓ PDF Reports: {len(reports)} files in {logger.reports_folder}")
    
    print("\n💡 Next Steps:")
    print("   1. Launch Dashboard: streamlit run dashboard/dashboard.py")
    print("   2. View CSV logs in data/ folder")
    print("   3. Check generated PDF reports")
    print("   4. Upload to GitHub with documentation")

def main():
    """Main entry point"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║     🗑️  SMART WASTE MANAGEMENT SYSTEM  🗑️                    ║
    ║     Bin Level Detection & IoT Simulation                     ║
    ║                                                              ║
    ║     Industry-Ready Project | GitHub Portfolio | Placement    ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    print("Select Mode:")
    print("   [1] Single Bin Simulation")
    print("   [2] Campus Multi-Bin Simulation")
    print("   [3] Test Scenarios (Empty to Full)")
    print("   [4] Exit")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == '1':
        run_single_bin_simulation()
    elif choice == '2':
        run_multi_bin_simulation()
    elif choice == '3':
        run_test_scenarios()
    elif choice == '4':
        print("Exiting...")
        sys.exit(0)
    else:
        print("Invalid choice! Please select 1, 2, 3, or 4")

if __name__ == "__main__":
    main()