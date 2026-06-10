"""
Bin Monitor Module
Monitors bin fill levels and triggers alerts
"""

import time
from datetime import datetime
from typing import Dict, List, Optional
import yaml
from .sensor_simulator import UltrasonicSensorSimulator, MultiBinSimulator

class BinMonitor:
    """
    Monitors a single bin and manages alert logic
    """
    
    def __init__(self, bin_id="Bin_001", config_path='config.yaml'):
        self.bin_id = bin_id
        self.sensor = UltrasonicSensorSimulator(config_path)
        
        with open(config_path, 'r') as file:
            self.config = yaml.safe_load(file)
        
        self.alert_threshold = self.config['alert']['threshold_percent']
        self.alert_cooldown = self.config['alert']['cooldown_seconds']
        self.last_alert_time = None
        self.current_status = "UNKNOWN"
        self.alert_active = False
        
        # Historical data
        self.reading_history = []
        self.alert_history = []
        
    def get_current_reading(self):
        """
        Get current bin reading with alert checking
        
        Returns:
            dict: Complete reading with alert status
        """
        reading = self.sensor.read_distance()
        
        # Determine status
        fill = reading['fill_percentage']
        reading['status'] = self._get_status_text(fill)
        reading['bin_id'] = self.bin_id
        
        # Check for alert
        alert_triggered = self._check_alert(fill)
        reading['alert_triggered'] = alert_triggered
        
        if alert_triggered:
            reading['alert_message'] = f"⚠️ ALERT: {self.bin_id} is {fill}% full! Schedule collection."
        else:
            reading['alert_message'] = None
        
        # Store in history
        self.reading_history.append(reading)
        if len(self.reading_history) > 100:  # Keep last 100 readings
            self.reading_history.pop(0)
        
        self.current_status = reading['status']
        self.alert_active = alert_triggered
        
        return reading
    
    def _check_alert(self, fill_percentage):
        """
        Check if alert should be triggered
        
        Args:
            fill_percentage: Current fill level
            
        Returns:
            bool: True if alert should trigger
        """
        # Check if fill exceeds threshold
        if fill_percentage >= self.alert_threshold:
            # Check cooldown
            if self.last_alert_time is None:
                self.last_alert_time = datetime.now()
                self.alert_history.append({
                    'timestamp': datetime.now(),
                    'fill_percentage': fill_percentage,
                    'message': f"Fill level reached {fill_percentage}%"
                })
                return True
            else:
                time_since_alert = (datetime.now() - self.last_alert_time).total_seconds()
                if time_since_alert >= self.alert_cooldown:
                    self.last_alert_time = datetime.now()
                    self.alert_history.append({
                        'timestamp': datetime.now(),
                        'fill_percentage': fill_percentage,
                        'message': f"Fill level reached {fill_percentage}% (re-alert)"
                    })
                    return True
        
        return False
    
    def _get_status_text(self, fill_percentage):
        """Get status text based on fill percentage"""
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
    
    def get_statistics(self):
        """Get statistical summary of readings"""
        if not self.reading_history:
            return None
        
        fills = [r['fill_percentage'] for r in self.reading_history]
        
        return {
            'bin_id': self.bin_id,
            'total_readings': len(self.reading_history),
            'avg_fill': round(sum(fills) / len(fills), 1),
            'max_fill': max(fills),
            'min_fill': min(fills),
            'current_fill': fills[-1] if fills else 0,
            'current_status': self.current_status,
            'alerts_triggered': len(self.alert_history),
            'alert_threshold': self.alert_threshold
        }
    
    def reset_alert(self):
        """Manually reset alert"""
        self.alert_active = False
        self.last_alert_time = None


class CampusMonitor:
    """
    Monitor multiple bins across a campus or city
    """
    
    def __init__(self, num_bins=5, config_path='config.yaml'):
        self.multi_sim = MultiBinSimulator(num_bins, config_path)
        self.bin_monitors = {}
        
        for bin_id in self.multi_sim.bins.keys():
            self.bin_monitors[bin_id] = BinMonitor(bin_id, config_path)
        
        self.num_bins = num_bins
        
    def get_all_readings(self):
        """Get readings from all bins"""
        readings = {}
        alerts = []
        
        for bin_id, monitor in self.bin_monitors.items():
            reading = monitor.get_current_reading()
            readings[bin_id] = reading
            if reading['alert_triggered']:
                alerts.append(reading)
        
        return {
            'readings': readings,
            'alerts': alerts,
            'total_bins': self.num_bins,
            'alert_count': len(alerts),
            'timestamp': datetime.now()
        }
    
    def get_summary_stats(self):
        """Get summary statistics for all bins"""
        stats = []
        for bin_id, monitor in self.bin_monitors.items():
            stats.append(monitor.get_statistics())
        
        # Calculate campus-wide stats
        avg_fill = sum([s['avg_fill'] for s in stats if s]) / len(stats) if stats else 0
        total_alerts = sum([s['alerts_triggered'] for s in stats if s])
        
        return {
            'bins': stats,
            'campus_avg_fill': round(avg_fill, 1),
            'total_alerts': total_alerts,
            'bins_with_alerts': len([s for s in stats if s and s['current_fill'] >= 80])
        }
    
    def set_bin_fill_manually(self, bin_id, fill_percentage):
        """Manually set a bin's fill level (for testing)"""
        if bin_id in self.bin_monitors:
            self.bin_monitors[bin_id].sensor.set_fill_level(fill_percentage)
    
    def get_recommendations(self):
        """Get collection recommendations based on current status"""
        all_readings = self.get_all_readings()
        
        recommendations = {
            'immediate_collection': [],
            'schedule_today': [],
            'monitor_only': [],
            'optimization_suggestion': ""
        }
        
        for bin_id, reading in all_readings['readings'].items():
            fill = reading['fill_percentage']
            
            if fill >= 90:
                recommendations['immediate_collection'].append(bin_id)
            elif fill >= 70:
                recommendations['schedule_today'].append(bin_id)
            else:
                recommendations['monitor_only'].append(bin_id)
        
        # Generate optimization suggestion
        if recommendations['immediate_collection']:
            recommendations['optimization_suggestion'] = f"🚨 Send collection team to: {', '.join(recommendations['immediate_collection'])}"
        elif recommendations['schedule_today']:
            recommendations['optimization_suggestion'] = f"📋 Plan collection route for: {', '.join(recommendations['schedule_today'])}"
        else:
            recommendations['optimization_suggestion'] = "✅ All bins at acceptable levels. No collection needed."
        
        return recommendations