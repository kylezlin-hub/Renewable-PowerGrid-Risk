"""
Plot Net Load, Load, and Real-Time Market Price for 7 selected days.
Shows the relationship between net load peak and real-time price.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import seaborn as sns

# Load data with prices
df = pd.read_csv('data/processed/hourly_load_renewable_merged_with_prices.csv')
df['datetime'] = pd.to_datetime(df['datetime'])

# Compute net load if not present
if 'NET_LOAD' not in df.columns:
    df['NET_LOAD'] = df['ERCOT.LOAD'] - df['ERCOT.WIND.GEN'] - df['ERCOT.PVGR.GEN']

df['date'] = df['datetime'].dt.date

# Pick 7 diverse days
dates = sorted(df['date'].unique())
indices = np.linspace(0, len(dates)-1, 7, dtype=int)
selected_dates = [dates[i] for i in indices]

# Replace incomplete dates (less than 24 hours) with the previous complete date
final_dates = []
for date in selected_dates:
    day_data = df[df['date'] == date]
    if len(day_data) >= 24:
        final_dates.append(date)
    else:
        # Find previous complete date
        prev_date = date
        for d in sorted(df['date'].unique())[::-1]:
            if d < date and len(df[df['date'] == d]) >= 24:
                prev_date = d
                break
        final_dates.append(prev_date)
        
selected_dates = final_dates

# Create figure with 7 subplots (one for each day)
fig, axes = plt.subplots(7, 1, figsize=(16, 14))
fig.suptitle('Real-Time Price vs Net Load vs Load (ERCOT North Hub)', 
             fontsize=16, fontweight='bold', y=0.995)

colors = sns.color_palette("husl", 7)

for idx, (date, ax, color) in enumerate(zip(selected_dates, axes, colors)):
    day_data = df[df['date'] == date].copy()
    day_data = day_data.sort_values('datetime')
    
    # Hour of day for x-axis
    hour_of_day = day_data['datetime'].dt.hour
    
    # Compute ramp rate (hourly change in net load)
    day_data['ramp_1h'] = day_data['NET_LOAD'].diff()
    
    # Create dual y-axes (Load/Net Load on left, Ramp on right)
    ax2 = ax.twinx()
    
    # Plot Load and Net Load on left axis
    ax.plot(hour_of_day, day_data['ERCOT.LOAD'].values, 'o-', 
            linewidth=2.5, markersize=4, label='Load', color=color, alpha=0.8)
    ax.plot(hour_of_day, day_data['NET_LOAD'].values, 's--', 
            linewidth=2.5, markersize=4, label='Net Load', color=color, alpha=0.4)
    
    # Plot ramp rate on right axis
    ax2.plot(hour_of_day, day_data['ramp_1h'].values, '^-', 
            linewidth=2, markersize=5, label='Ramp Rate (1h)', color='darkgreen', alpha=0.6)
    
    # Find peaks
    load_peak_idx = day_data['ERCOT.LOAD'].idxmax()
    netload_peak_idx = day_data['NET_LOAD'].idxmax()
    
    load_peak_hour = day_data.loc[load_peak_idx, 'datetime'].hour
    load_peak_value = day_data.loc[load_peak_idx, 'ERCOT.LOAD']
    
    netload_peak_hour = day_data.loc[netload_peak_idx, 'datetime'].hour
    netload_peak_value = day_data.loc[netload_peak_idx, 'NET_LOAD']
    
    # Find max positive ramp rate
    max_ramp_idx = day_data['ramp_1h'].idxmax()
    max_ramp_hour = day_data.loc[max_ramp_idx, 'datetime'].hour
    max_ramp_value = day_data.loc[max_ramp_idx, 'ramp_1h']
    
    # Mark peaks: Star for net_load peak, Diamond for load peak
    ax.plot(netload_peak_hour, netload_peak_value, marker='*', markersize=25, 
            color='red', markeredgecolor='darkred', markeredgewidth=1.5, zorder=5)
    ax.plot(load_peak_hour, load_peak_value, marker='D', markersize=12, 
            color='blue', markeredgecolor='darkblue', markeredgewidth=1.5, zorder=5)
    
    # Mark max positive ramp rate with small triangle
    ax2.plot(max_ramp_hour, max_ramp_value, marker='^', markersize=10, 
            color='darkgreen', markeredgecolor='black', markeredgewidth=1, zorder=5)
    
    # Formatting
    ax.set_xlim(-0.5, 23.5)
    ax.set_xlabel('Hour of Day', fontsize=10)
    ax.set_ylabel('Power (MW)', fontsize=10, color='black')
    ax2.set_ylabel('Ramp Rate (MW/h)', fontsize=10, color='darkgreen')
    ax.set_title(f'{date}', fontsize=11, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle=':')
    ax.set_xticks(range(0, 24, 2))
    
    # Color the y-axes
    ax.tick_params(axis='y', labelcolor='black')
    ax2.tick_params(axis='y', labelcolor='darkgreen')
    
    # Combine legends
    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=9, framealpha=0.95)
    
    # Add peak information
    info_text = f'Net Load Peak: {netload_peak_value:.0f} MW @ {netload_peak_hour:02d}:00\n'
    info_text += f'Load Peak: {load_peak_value:.0f} MW @ {load_peak_hour:02d}:00\n'
    info_text += f'Max Ramp: {max_ramp_value:.0f} MW/h @ {max_ramp_hour:02d}:00'
    
    ax.text(0.98, 0.95, info_text, 
            transform=ax.transAxes, fontsize=8, 
            verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.7))

plt.tight_layout()
plt.savefig('figures/netload_load_price_comparison.png', dpi=300, bbox_inches='tight')
print("[OK] Plot saved to figures/netload_load_price_comparison.png (Load, Net Load, Ramp Rate)")

# Print detailed analysis
print("\n" + "="*110)
print("NET LOAD, RAMP RATE, AND LOAD ANALYSIS - 7 SELECTED DAYS")
print("="*110)
print(f"{'Date':<15} {'Load Peak':<18} {'Net Load Peak':<20} {'Max Ramp':<18} {'Ramp Hour':<12}")
print("-"*110)

for date in selected_dates:
    day_data = df[df['date'] == date].copy()
    day_data['ramp_1h'] = day_data['NET_LOAD'].diff()
    
    load_peak_idx = day_data['ERCOT.LOAD'].idxmax()
    netload_peak_idx = day_data['NET_LOAD'].idxmax()
    max_ramp_idx = day_data['ramp_1h'].idxmax()
    
    load_peak_time = day_data.loc[load_peak_idx, 'datetime']
    load_peak_value = day_data.loc[load_peak_idx, 'ERCOT.LOAD']
    load_peak_hour = load_peak_time.hour
    
    netload_peak_time = day_data.loc[netload_peak_idx, 'datetime']
    netload_peak_value = day_data.loc[netload_peak_idx, 'NET_LOAD']
    netload_peak_hour = netload_peak_time.hour
    
    max_ramp_time = day_data.loc[max_ramp_idx, 'datetime']
    max_ramp_value = day_data.loc[max_ramp_idx, 'ramp_1h']
    max_ramp_hour = max_ramp_time.hour
    
    print(f"{str(date):<15} {load_peak_value:>8.0f} MW @ {load_peak_hour:02d}:00  "
          f"{netload_peak_value:>8.0f} MW @ {netload_peak_hour:02d}:00  "
          f"{max_ramp_value:>8.0f} MW/h    @ {max_ramp_hour:02d}:00")

print("="*110)
print("\nKey Insights:")
print("  STAR   = Net Load Peak hour (highest residual demand)")
print("  DIAMOND = Load Peak hour (highest total demand)")
print("  TRIANGLE = Max Positive Ramp Rate hour (fastest net load increase)")
print("  -> Positive ramp indicates rapid increase in net load (requires fast-ramping generators)")
