"""
Sensor Simulator Module
Simulates HC-SR04 Ultrasonic Sensor readings without hardware
"""

import random
import numpy as np
from datetime import datetime
import yaml

class UltrasonicSensorSimulator:
    """
    Simulates an ultrasonic sensor measuring distance to waste surface
    """
    
    def __init__(self, config_path='config.yaml'):
        """Initialize the sensor simulator with configuration"""
        with open(config_path, 'r') as file:
            self.config = yaml.safe_load(file)
        
        self.bin_height = self.config['bin']['height_cm']
        self.empty_distance = self.config['bin']['empty_distance_cm']
        self.full_distance = self.config['bin']['full_threshold_cm']
        self.noise_percentage = self.config['simulation']['noise_percentage']
        
        # Current fill level (0-100%)
        self.current_fill_percentage = 0
        
        # Simulation mode: 'linear', 'random', or 'pattern'
        self.simulation_mode = 'pattern'  # can be changed
        
        # Predefined patterns for demonstration
        self.fill_patterns = {
            'empty': 0,
            'quarter': 25,
            'half': 50,
            'three_quarter': 75,
            'full': 95
        }
        
    def calculate_distance_from_fill(self, fill_percentage):
        """
        Convert fill percentage to distance reading
        
        Args:
            fill_percentage: 0-100% fill level
            
        Returns:
            distance_cm: Simulated distance in cm
        """
        # When empty (0% fill) = full bin height (30cm)
        # When full (100% fill) = near 0cm (threshold distance)
        distance = self.bin_height * (1 - fill_percentage / 100)
        
        # Ensure distance stays within realistic bounds
        distance = max(self.full_distance, min(distance, self.empty_distance))
        
        return distance
    
    def calculate_fill_from_distance(self, distance_cm):
        """
        Convert distance reading to fill percentage
        
        Args:
            distance_cm: Measured distance in cm
            
        Returns:
            fill_percentage: 0-100% fill level
        """
        fill = (1 - (distance_cm / self.bin_height)) * 100
        
        # Clamp between 0 and 100
        fill = max(0, min(100, fill))
        
        return fill
    
    def add_noise(self, value):
        """
        Add random noise to simulate real sensor readings
        
        Args:
            value: Original value
            
        Returns:
            Noisy value
        """
        noise = random.uniform(-self.noise_percentage, self.noise_percentage) / 100
        noisy_value = value * (1 + noise)
        return noisy_value
    
    def read_distance(self, manual_fill_percentage=None):
        """
        Simulate reading distance from sensor
        
        Args:
            manual_fill_percentage: Override automatic fill calculation
            
        Returns:
            dict: Contains distance, fill_percentage, timestamp
        """
        if manual_fill_percentage is not None:
            fill = manual_fill_percentage
        else:
            # Simulate gradual filling over time
            fill = self._simulate_fill_level()
        
        # Calculate ideal distance from fill level
        distance = self.calculate_distance_from_fill(fill)
        
        # Add random noise to simulate real sensor
        noisy_distance = self.add_noise(distance)
        
        # Recalculate fill from noisy distance (more realistic)
        measured_fill = self.calculate_fill_from_distance(noisy_distance)
        
        return {
            'timestamp': datetime.now(),
            'distance_cm': round(noisy_distance, 2),
            'fill_percentage': round(measured_fill, 1),
            'raw_fill': fill  # For debugging
        }
    
    def _simulate_fill_level(self):
        """
        Simulate fill level based on mode
        
        Returns:
            fill_percentage: 0-100
        """
        if self.simulation_mode == 'linear':
            # Gradually increase over time
            self.current_fill_percentage += random.uniform(0.5, 2)
            if self.current_fill_percentage > 100:
                self.current_fill_percentage = 0  # Reset
            return self.current_fill_percentage
        
        elif self.simulation_mode == 'random':
            # Random fill level
            return random.uniform(0, 100)
        
        elif self.simulation_mode == 'pattern':
            # Simulate realistic filling pattern
            # Morning: emptying, Afternoon: filling, Evening: peak
            hour = datetime.now().hour
            
            if 6 <= hour < 9:  # Morning - emptying
                self.current_fill_percentage -= random.uniform(0, 10)
                self.current_fill_percentage = max(0, self.current_fill_percentage)
            elif 9 <= hour < 17:  # Daytime - gradual filling
                self.current_fill_percentage += random.uniform(1, 8)
            elif 17 <= hour < 22:  # Evening - peak filling
                self.current_fill_percentage += random.uniform(2, 12)
            else:  # Night - minimal change
                self.current_fill_percentage += random.uniform(0, 2)
            
            # Reset if full (simulating collection)
            if self.current_fill_percentage > 100:
                self.current_fill_percentage = random.uniform(0, 15)  # Collected
            
            return self.current_fill_percentage
        
        return 0
    
    def set_fill_level(self, fill_percentage):
        """Manually set fill level for testing"""
        self.current_fill_percentage = fill_percentage
    
    def calibrate(self, empty_distance, full_distance):
        """Calibrate sensor for specific bin"""
        self.empty_distance = empty_distance
        self.full_distance = full_distance
        print(f"Calibrated: Empty={empty_distance}cm, Full={full_distance}cm")


class MultiBinSimulator:
    """Simulate multiple bins for campus/city deployment"""
    
    def __init__(self, num_bins=3, config_path='config.yaml'):
        self.bins = {}
        for i in range(num_bins):
            self.bins[f"Bin_{i+1}"] = UltrasonicSensorSimulator(config_path)
        
        self.num_bins = num_bins
    
    def read_all_bins(self):
        """Read data from all simulated bins"""
        readings = {}
        for bin_id, sensor in self.bins.items():
            readings[bin_id] = sensor.read_distance()
        return readings
    
    def set_bin_fill(self, bin_id, fill_percentage):
        """Manually set a specific bin's fill level"""
        if bin_id in self.bins:
            self.bins[bin_id].set_fill_level(fill_percentage)
    
    def get_bin_status_summary(self):
        """Get summary of all bin statuses"""
        summary = {}
        for bin_id, sensor in self.bins.items():
            reading = sensor.read_distance()
            summary[bin_id] = {
                'fill': reading['fill_percentage'],
                'distance': reading['distance_cm'],
                'status': self._get_status_text(reading['fill_percentage'])
            }
        return summary
    
    def _get_status_text(self, fill_percentage):
        """Convert fill percentage to status text"""
        if fill_percentage < 20:
            return "EMPTY"
        elif fill_percentage < 40:
            return "LOW"
        elif fill_percentage < 70:
            return "MEDIUM"
        elif fill_percentage < 90:
            return "HIGH"
        else:
            return "FULL"