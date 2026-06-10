"""
Generate a simple circuit diagram using matplotlib
Run: python generate_circuit_diagram.py
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.path import Path

# Create figure
fig, ax = plt.subplots(1, 1, figsize=(12, 8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 8)
ax.set_aspect('equal')
ax.axis('off')
ax.set_title("ESP32 Smart Waste Bin Circuit Diagram", fontsize=16, fontweight='bold')

# Draw ESP32 (main microcontroller)
esp32 = patches.Rectangle((3.5, 3), 3, 1.5, linewidth=2, edgecolor='black', facecolor='lightblue')
ax.add_patch(esp32)
ax.text(5, 3.75, "ESP32", ha='center', va='center', fontweight='bold')

# Draw Ultrasonic Sensor (HC-SR04)
ultrasonic = patches.Rectangle((1, 5.5), 2, 1, linewidth=2, edgecolor='black', facecolor='lightgreen')
ax.add_patch(ultrasonic)
ax.text(2, 6, "HC-SR04", ha='center', va='center', fontsize=10)
ax.text(2, 5.7, "Ultrasonic", ha='center', va='center', fontsize=8)

# Draw Buzzer
buzzer = patches.Circle((7.5, 6), 0.5, linewidth=2, edgecolor='black', facecolor='yellow')
ax.add_patch(buzzer)
ax.text(7.5, 6, "🔔", ha='center', va='center', fontsize=12)

# Draw LED
led = patches.Circle((8.5, 4.5), 0.4, linewidth=2, edgecolor='black', facecolor='red')
ax.add_patch(led)
ax.text(8.5, 4.5, "●", ha='center', va='center', fontsize=10)

# Draw connections (wires)
# VCC (5V)
ax.plot([3, 1.5], [4.2, 5.5], 'k-', linewidth=1.5)
ax.text(2.2, 4.8, "VCC", fontsize=8, color='red')

# GND
ax.plot([3, 1.5], [3.3, 5.5], 'k-', linewidth=1.5)
ax.text(2.2, 4.4, "GND", fontsize=8, color='black')

# TRIG (GPIO 5)
ax.plot([3.5, 1.5], [3.3, 5.2], 'k-', linewidth=1.5)
ax.text(2.3, 4.2, "TRIG (GPIO5)", fontsize=8, color='blue')

# ECHO (GPIO 18)
ax.plot([3.5, 1.5], [3.8, 5.2], 'k-', linewidth=1.5)
ax.text(2.3, 4.6, "ECHO (GPIO18)", fontsize=8, color='blue')

# Buzzer connection (GPIO 12)
ax.plot([6.5, 7.2], [3.8, 5.5], 'k-', linewidth=1.5)
ax.text(6.8, 4.6, "GPIO12", fontsize=8, color='green')

# LED connection (GPIO 13)
ax.plot([6.5, 8.3], [3.8, 4.5], 'k-', linewidth=1.5)
ax.text(7.4, 4.2, "GPIO13", fontsize=8, color='green')

# Add labels and descriptions
ax.text(5, 2, "Power: 5V USB or Battery", ha='center', fontsize=10, style='italic')
ax.text(5, 1.5, "Connect all GND pins together", ha='center', fontsize=9, color='gray')
ax.text(5, 1, "Use voltage divider for ECHO (5V → 3.3V)", ha='center', fontsize=9, color='red')

# Add title box
props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
ax.text(5, 7.5, "Smart Waste Bin Circuit Diagram", ha='center', fontsize=14, 
        fontweight='bold', bbox=props)

# Save
plt.tight_layout()
plt.savefig('circuit_diagram/wiring_diagram.png', dpi=150, bbox_inches='tight')
plt.savefig('circuit_diagram/wiring_diagram.pdf', bbox_inches='tight')
print("✅ Circuit diagram saved to circuit_diagram/")

# Also save component layout
plt.figure(figsize=(10, 6))
ax2 = plt.subplot(111)
ax2.axis('off')
components = [
    "COMPONENT LIST:",
    "",
    "1. ESP32 Microcontroller (Wi-Fi enabled)",
    "2. HC-SR04 Ultrasonic Sensor",
    "3. Buzzer (5V)",
    "4. LED (Red - Alert indicator)",
    "5. Resistors (220Ω for LED)",
    "6. Breadboard and Jumper Wires",
    "7. 5V Power Supply / USB Cable",
    "",
    "PIN CONNECTIONS:",
    "• HC-SR04 VCC → ESP32 5V",
    "• HC-SR04 GND → ESP32 GND",
    "• HC-SR04 TRIG → ESP32 GPIO5",
    "• HC-SR04 ECHO → ESP32 GPIO18",
    "• Buzzer (+) → ESP32 GPIO12",
    "• Buzzer (-) → ESP32 GND",
    "• LED (+) → ESP32 GPIO13",
    "• LED (-) → ESP32 GND (via resistor)"
]
for i, text in enumerate(components):
    ax2.text(0.1, 0.9 - i*0.05, text, fontsize=10, transform=ax2.transAxes)
plt.savefig('circuit_diagram/components_list.png', dpi=150, bbox_inches='tight')
print("✅ Components list saved to circuit_diagram/")

print("\n✅ All circuit diagrams generated!")