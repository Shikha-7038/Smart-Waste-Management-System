"""
Predefined Simulation Scenarios for Testing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.bin_monitor import BinMonitor
from app.data_logger import DataLogger
import time

class ScenarioTester:
    """Test different bin fill scenarios"""
    
    def __init__(self):
        self.monitor = BinMonitor()
        self.logger = DataLogger()
    
    def test_empty_bin(self):
        """Test: Empty bin (0% fill)"""
        print("\n🧪 TEST: Empty Bin")
        self.monitor.sensor.set_fill_level(0)
        reading = self.monitor.get_current_reading()
        self._display_reading(reading)
        return reading
    
    def test_quarter_full(self):
        """Test: Quarter full (25% fill)"""
        print("\n🧪 TEST: Quarter Full Bin")
        self.monitor.sensor.set_fill_level(25)
        reading = self.monitor.get_current_reading()
        self._display_reading(reading)
        return reading
    
    def test_half_full(self):
        """Test: Half full (50% fill)"""
        print("\n🧪 TEST: Half Full Bin")
        self.monitor.sensor.set_fill_level(50)
        reading = self.monitor.get_current_reading()
        self._display_reading(reading)
        return reading
    
    def test_almost_full(self):
        """Test: Almost full (75% fill)"""
        print("\n🧪 TEST: Almost Full Bin")
        self.monitor.sensor.set_fill_level(75)
        reading = self.monitor.get_current_reading()
        self._display_reading(reading)
        return reading
    
    def test_full_bin_alert(self):
        """Test: Full bin with alert (85% fill)"""
        print("\n🧪 TEST: Full Bin - ALERT EXPECTED")
        self.monitor.sensor.set_fill_level(85)
        reading = self.monitor.get_current_reading()
        self._display_reading(reading)
        
        if reading['alert_triggered']:
            print(f"   ✅ Alert triggered correctly!")
        else:
            print(f"   ❌ Alert should have triggered!")
        
        return reading
    
    def test_overflow_bin(self):
        """Test: Overflow bin (100% fill)"""
        print("\n🧪 TEST: Overflow Bin - CRITICAL ALERT")
        self.monitor.sensor.set_fill_level(100)
        reading = self.monitor.get_current_reading()
        self._display_reading(reading)
        return reading
    
    def test_time_lapse_filling(self):
        """Test: Simulate filling over time"""
        print("\n🧪 TEST: Time-lapse Filling Simulation")
        print("   Simulating 24-hour fill pattern (compressed)")
        
        fill_levels = [5, 15, 30, 45, 60, 75, 88, 95, 85, 70, 50, 35, 20, 10]
        times = ["6 AM", "8 AM", "10 AM", "12 PM", "2 PM", "4 PM", "6 PM", "8 PM", 
                "10 PM", "12 AM", "2 AM", "4 AM", "6 AM", "8 AM"]
        
        for fill, time_label in zip(fill_levels, times):
            self.monitor.sensor.set_fill_level(fill)
            reading = self.monitor.get_current_reading()
            print(f"   {time_label:6s} → {reading['fill_percentage']:5.1f}% | {reading['status']}")
            time.sleep(1)
        
        print("\n   ✅ Time-lapse simulation complete")
    
    def test_multiple_bins_scenario(self):
        """Test: Different bins at different fill levels"""
        print("\n🧪 TEST: Multiple Bins Scenario")
        
        from app.sensor_simulator import MultiBinSimulator
        multi = MultiBinSimulator(num_bins=4)
        
        scenarios = [
            ("Bin_A", "Office", 15),
            ("Bin_B", "Cafeteria", 72),
            ("Bin_C", "Park", 45),
            ("Bin_D", "Dormitory", 91)
        ]
        
        for bin_id, location, fill in scenarios:
            multi.set_bin_fill(bin_id, fill)
            reading = multi.bins[bin_id].read_distance()
            
            alert_mark = "⚠️" if reading['fill_percentage'] >= 80 else "✓"
            print(f"   {alert_mark} {bin_id:8s} ({location:12s}): {reading['fill_percentage']:5.1f}%")
        
        print("\n   ✅ Multi-bin simulation complete")
    
    def _display_reading(self, reading):
        """Helper to display reading"""
        print(f"   Distance: {reading['distance_cm']:.1f} cm")
        print(f"   Fill: {reading['fill_percentage']:.1f}%")
        print(f"   Status: {reading['status']}")
        if reading['alert_triggered']:
            print(f"   🔔 {reading['alert_message']}")
    
    def run_all_tests(self):
        """Run all test scenarios"""
        print("="*60)
        print("🧪 SMART WASTE MANAGEMENT - COMPLETE TEST SUITE")
        print("="*60)
        
        self.test_empty_bin()
        time.sleep(1)
        self.test_quarter_full()
        time.sleep(1)
        self.test_half_full()
        time.sleep(1)
        self.test_almost_full()
        time.sleep(1)
        self.test_full_bin_alert()
        time.sleep(1)
        self.test_overflow_bin()
        time.sleep(2)
        self.test_time_lapse_filling()
        time.sleep(2)
        self.test_multiple_bins_scenario()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS COMPLETED")
        print("="*60)
        
        # Generate test report
        print("\n📄 Generating test report...")
        report_path = self.logger.generate_pdf_report("Test_Report")
        print(f"   Report saved: {report_path}")

if __name__ == "__main__":
    tester = ScenarioTester()
    tester.run_all_tests()