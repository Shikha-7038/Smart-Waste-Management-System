"""
Generate 5 Professional Charts for Output Folder (No seaborn required)
Run: python generate_charts.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import os
import random

# Create charts folder if it doesn't exist
os.makedirs("outputs/charts", exist_ok=True)

# Set professional style
plt.style.use('seaborn-v0_8-darkgrid' if 'seaborn-v0_8-darkgrid' in plt.style.available else 'default')

# Generate sample data (simulating 7 days of bin readings)
print("Generating sample data...")

# Create 7 days of hourly data
dates = []
fills = []
bin_names = []

start_date = datetime.now() - timedelta(days=7)

for day in range(7):
    for hour in range(24):
        timestamp = start_date + timedelta(days=day, hours=hour)
        
        # Simulate realistic fill pattern
        if 6 <= hour <= 9:  # Morning - emptying
            base_fill = random.uniform(5, 20)
        elif 9 <= hour <= 17:  # Daytime - gradual filling
            base_fill = 30 + (hour - 9) * 4 + random.uniform(-5, 5)
        elif 17 <= hour <= 22:  # Evening - peak filling
            base_fill = 65 + (hour - 17) * 6 + random.uniform(-8, 8)
        else:  # Night
            base_fill = random.uniform(70, 90)
        
        fill = min(100, max(0, base_fill))
        
        dates.append(timestamp)
        fills.append(fill)
        bin_names.append(f"Bin_{random.randint(1, 5)}")

df = pd.DataFrame({
    'timestamp': dates,
    'fill_percentage': fills,
    'bin_id': bin_names
})

print(f"✅ Generated {len(df)} data points")

# ============================================
# CHART 1: Fill Level Trend Over Time (Line Chart)
# ============================================
print("\n📊 Generating Chart 1: Fill Level Trend...")

fig, ax = plt.subplots(figsize=(14, 6))

# Plot line for each bin
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
for idx, bin_id in enumerate(df['bin_id'].unique()[:5]):
    bin_data = df[df['bin_id'] == bin_id]
    ax.plot(bin_data['timestamp'], bin_data['fill_percentage'], 
            label=bin_id, linewidth=2, alpha=0.7, color=colors[idx % len(colors)])

# Add threshold line
ax.axhline(y=80, color='red', linestyle='--', linewidth=2, label='Alert Threshold (80%)')
ax.axhline(y=90, color='orange', linestyle=':', linewidth=2, label='Critical (90%)')

# Customize chart
ax.set_xlabel('Date and Time', fontsize=12, fontweight='bold')
ax.set_ylabel('Fill Percentage (%)', fontsize=12, fontweight='bold')
ax.set_title('Smart Waste Bin Fill Level Trend - 7 Day Analysis', fontsize=14, fontweight='bold', pad=20)
ax.legend(loc='upper left', fontsize=10)
ax.grid(True, alpha=0.3)
ax.set_ylim(0, 105)

# Add background colors for different zones
ax.axhspan(0, 80, alpha=0.1, color='green')
ax.axhspan(80, 90, alpha=0.1, color='yellow')
ax.axhspan(90, 100, alpha=0.1, color='red')

plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('outputs/charts/1_fill_level_trend.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✅ Saved: outputs/charts/1_fill_level_trend.png")

# ============================================
# CHART 2: Bin Fill Comparison (Bar Chart)
# ============================================
print("\n📊 Generating Chart 2: Bin Fill Comparison...")

# Calculate average fill per bin
bin_avg = df.groupby('bin_id')['fill_percentage'].mean().sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(10, 6))

# Create bars with different colors based on fill level
colors = []
for fill in bin_avg.values:
    if fill >= 80:
        colors.append('#f44336')  # Red - Alert
    elif fill >= 60:
        colors.append('#ff9800')  # Orange - Warning
    elif fill >= 30:
        colors.append('#4caf50')  # Green - Normal
    else:
        colors.append('#2196f3')  # Blue - Low

bars = ax.bar(range(len(bin_avg)), bin_avg.values, color=colors, edgecolor='black', linewidth=1.5)
ax.set_xticks(range(len(bin_avg)))
ax.set_xticklabels(bin_avg.index, rotation=45, ha='right')

# Add value labels on top of bars
for bar, value in zip(bars, bin_avg.values):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height + 1,
            f'{value:.1f}%', ha='center', va='bottom', fontweight='bold')

# Add threshold line
ax.axhline(y=80, color='red', linestyle='--', linewidth=2, label='Alert Threshold')

# Customize chart
ax.set_xlabel('Bin ID', fontsize=12, fontweight='bold')
ax.set_ylabel('Average Fill Percentage (%)', fontsize=12, fontweight='bold')
ax.set_title('Average Fill Level by Bin - 7 Day Summary', fontsize=14, fontweight='bold', pad=20)
ax.set_ylim(0, 100)
ax.legend(loc='upper right')
ax.grid(True, axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('outputs/charts/2_bin_comparison.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✅ Saved: outputs/charts/2_bin_comparison.png")

# ============================================
# CHART 3: Alert Frequency by Hour (Bar Chart)
# ============================================
print("\n📊 Generating Chart 3: Alert Frequency by Hour...")

# Generate alert data (when fill exceeds 80%)
alert_data = df[df['fill_percentage'] >= 80].copy()
alert_data['hour'] = alert_data['timestamp'].dt.hour

# Count alerts per hour
hourly_alerts = alert_data.groupby('hour').size().reset_index(name='count')

# Ensure all hours 0-23 are present
all_hours = pd.DataFrame({'hour': range(24)})
hourly_alerts = all_hours.merge(hourly_alerts, on='hour', how='left').fillna(0)

fig, ax = plt.subplots(figsize=(12, 6))

# Create bars with gradient colors
max_count = hourly_alerts['count'].max() if hourly_alerts['count'].max() > 0 else 1
colors = plt.cm.YlOrRd(hourly_alerts['count'] / max_count)
bars = ax.bar(hourly_alerts['hour'], hourly_alerts['count'], color=colors, edgecolor='black', linewidth=1)

# Add value labels
for bar, count in zip(bars, hourly_alerts['count']):
    if count > 0:
        ax.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.5,
                f'{int(count)}', ha='center', va='bottom', fontsize=9)

# Customize chart
ax.set_xlabel('Hour of Day (24-hour format)', fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Alerts', fontsize=12, fontweight='bold')
ax.set_title('Alert Frequency Distribution by Hour of Day', fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(range(0, 24, 2))
ax.set_xticklabels([f'{h}:00' for h in range(0, 24, 2)])
ax.grid(True, axis='y', alpha=0.3)

# Add annotations for peak hours
if len(hourly_alerts) > 0 and hourly_alerts['count'].max() > 0:
    peak_hour = hourly_alerts.loc[hourly_alerts['count'].idxmax(), 'hour']
    peak_count = hourly_alerts['count'].max()
    ax.annotate(f'Peak: {peak_hour}:00\n({int(peak_count)} alerts)', 
                xy=(peak_hour, peak_count), xytext=(min(peak_hour+3, 23), peak_count+2),
                arrowprops=dict(arrowstyle='->', color='red', lw=1.5),
                fontsize=10, fontweight='bold', color='red')

plt.tight_layout()
plt.savefig('outputs/charts/3_alert_frequency.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✅ Saved: outputs/charts/3_alert_frequency.png")

# ============================================
# CHART 4: Fill Level Distribution (Histogram)
# ============================================
print("\n📊 Generating Chart 4: Fill Level Distribution...")

fig, ax = plt.subplots(figsize=(12, 6))

# Create histogram
n, bins, patches = ax.hist(df['fill_percentage'], bins=20, edgecolor='black', 
                            alpha=0.7, color='steelblue')

# Color code the bins
for i, (patch, left_edge) in enumerate(zip(patches, bins[:-1])):
    if left_edge >= 80:
        patch.set_facecolor('#f44336')
    elif left_edge >= 60:
        patch.set_facecolor('#ff9800')
    elif left_edge >= 30:
        patch.set_facecolor('#4caf50')
    else:
        patch.set_facecolor('#2196f3')

# Add vertical lines for thresholds
ax.axvline(x=80, color='red', linestyle='--', linewidth=2, label='Alert Threshold')
ax.axvline(x=50, color='orange', linestyle=':', linewidth=2, label='Half Full')

# Customize chart
ax.set_xlabel('Fill Percentage (%)', fontsize=12, fontweight='bold')
ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
ax.set_title('Distribution of Bin Fill Levels - Statistical Analysis', fontsize=14, fontweight='bold', pad=20)
ax.legend(loc='upper right')
ax.grid(True, alpha=0.3)

# Add statistics box
stats_text = f'Mean: {df["fill_percentage"].mean():.1f}%\nMedian: {df["fill_percentage"].median():.1f}%\nStd Dev: {df["fill_percentage"].std():.1f}%'
props = dict(boxstyle='round', facecolor='wheat', alpha=0.8)
ax.text(0.95, 0.95, stats_text, transform=ax.transAxes, fontsize=10,
        verticalalignment='top', horizontalalignment='right', bbox=props)

plt.tight_layout()
plt.savefig('outputs/charts/4_fill_distribution.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✅ Saved: outputs/charts/4_fill_distribution.png")

# ============================================
# CHART 5: Heatmap - Fill Levels by Day and Time
# ============================================
print("\n📊 Generating Chart 5: Fill Level Heatmap...")

# Create pivot table for heatmap
df['day'] = df['timestamp'].dt.strftime('%A')
df['hour'] = df['timestamp'].dt.hour

# Order days correctly
day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
heatmap_data = df.pivot_table(index='day', columns='hour', values='fill_percentage', aggfunc='mean')
heatmap_data = heatmap_data.reindex(day_order)

fig, ax = plt.subplots(figsize=(14, 8))

# Create heatmap
im = ax.imshow(heatmap_data.values, cmap='YlOrRd', aspect='auto', interpolation='nearest')

# Customize axes
ax.set_xticks(range(0, 24, 2))
ax.set_xticklabels([f'{h}:00' for h in range(0, 24, 2)], rotation=45, ha='right')
ax.set_yticks(range(len(day_order)))
ax.set_yticklabels(day_order)
ax.set_xlabel('Hour of Day', fontsize=12, fontweight='bold')
ax.set_ylabel('Day of Week', fontsize=12, fontweight='bold')
ax.set_title('Fill Level Heatmap - Day vs Time Analysis', fontsize=14, fontweight='bold', pad=20)

# Add colorbar
cbar = plt.colorbar(im, ax=ax)
cbar.set_label('Fill Percentage (%)', fontsize=11, fontweight='bold')

# Add text annotations in each cell
for i in range(len(day_order)):
    for j in range(0, 24, 3):  # Show every 3rd hour to avoid clutter
        if j < heatmap_data.shape[1]:
            value = heatmap_data.iloc[i, j]
            if not pd.isna(value):
                text_color = 'white' if value > 70 else 'black'
                ax.text(j, i, f'{value:.0f}', ha='center', va='center', 
                       color=text_color, fontsize=8, fontweight='bold')

plt.tight_layout()
plt.savefig('outputs/charts/5_heatmap_day_time.png', dpi=300, bbox_inches='tight')
plt.close()
print("   ✅ Saved: outputs/charts/5_heatmap_day_time.png")

# ============================================
# Generate Summary Report
# ============================================
print("\n" + "="*50)
print("✅ ALL 5 CHARTS GENERATED SUCCESSFULLY!")
print("="*50)

print("\n📁 Charts saved in: outputs/charts/")
print("\n📊 Generated Charts:")
print("   1. 1_fill_level_trend.png - Fill level trend over 7 days")
print("   2. 2_bin_comparison.png - Average fill comparison between bins")
print("   3. 3_alert_frequency.png - Alert frequency by hour of day")
print("   4. 4_fill_distribution.png - Statistical distribution of fill levels")
print("   5. 5_heatmap_day_time.png - Heatmap showing fill by day and time")

# Display chart statistics
print("\n📈 Chart Statistics:")
print(f"   Total Data Points Analyzed: {len(df)}")
print(f"   Average Fill Level: {df['fill_percentage'].mean():.1f}%")
print(f"   Total Alerts (>=80%): {len(df[df['fill_percentage'] >= 80])}")
print(f"   Critical Alerts (>=90%): {len(df[df['fill_percentage'] >= 90])}")

if len(alert_data) > 0:
    peak_hour = alert_data['hour'].mode()[0]
    print(f"   Peak Alert Hour: {peak_hour}:00")
else:
    print(f"   Peak Alert Hour: No alerts generated")

print("\n💡 Next Steps:")
print("   1. Check outputs/charts/ folder for your 5 charts")
print("   2. Add these charts to your GitHub README")
print("   3. Use them in project documentation")
print("\n✨ Done!")