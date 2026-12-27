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
    
    # Create dual y-axes
    ax2 = ax.twinx()
    
    # Plot Load and Net Load on left axis
    ax.plot(hour_of_day, day_data['ERCOT.LOAD'].values, 'o-', 
            linewidth=2.5, markersize=4, label='Load', color=color, alpha=0.8)
    ax.plot(hour_of_day, day_data['NET_LOAD'].values, 's--', 
            linewidth=2.5, markersize=4, label='Net Load', color=color, alpha=0.4)
    
    # Plot RTM Price on right axis
    ax2.plot(hour_of_day, day_data['RTM_PRICE_NORTH'].values, '^-', 
            linewidth=2.5, markersize=5, label='RTM Price', color='darkred', alpha=0.6)
    
    # Find peaks
    load_peak_idx = day_data['ERCOT.LOAD'].idxmax()
    netload_peak_idx = day_data['NET_LOAD'].idxmax()
    price_peak_idx = day_data['RTM_PRICE_NORTH'].idxmax()
    
    load_peak_hour = day_data.loc[load_peak_idx, 'datetime'].hour
    load_peak_value = day_data.loc[load_peak_idx, 'ERCOT.LOAD']
    
    netload_peak_hour = day_data.loc[netload_peak_idx, 'datetime'].hour
    netload_peak_value = day_data.loc[netload_peak_idx, 'NET_LOAD']
    
    price_peak_hour = day_data.loc[price_peak_idx, 'datetime'].hour
    price_peak_value = day_data.loc[price_peak_idx, 'RTM_PRICE_NORTH']
    
    # Mark peaks
    ax.plot(netload_peak_hour, netload_peak_value, marker='*', markersize=25, 
            color='red', markeredgecolor='darkred', markeredgewidth=1.5, zorder=5)
    ax.plot(load_peak_hour, load_peak_value, marker='D', markersize=12, 
            color='blue', markeredgecolor='darkblue', markeredgewidth=1.5, zorder=5)
    ax2.plot(price_peak_hour, price_peak_value, marker='P', markersize=14, 
            color='darkred', markeredgecolor='black', markeredgewidth=1.5, zorder=5)
    
    # Formatting
    ax.set_xlim(-0.5, 23.5)
    ax.set_xlabel('Hour of Day', fontsize=10)
    ax.set_ylabel('Power (MW)', fontsize=10, color='black')
    ax2.set_ylabel('Real-Time Price ($/MWh)', fontsize=10, color='darkred')
    ax.set_title(f'{date}', fontsize=11, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle=':')
    ax.set_xticks(range(0, 24, 2))
    
    # Color the y-axes
    ax.tick_params(axis='y', labelcolor='black')
    ax2.tick_params(axis='y', labelcolor='darkred')
    
    # Combine legends
    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=9, framealpha=0.95)
    
    # Add peak information
    price_at_netload_peak = day_data.loc[netload_peak_idx, 'RTM_PRICE_NORTH']
    info_text = f'Net Load Peak: {price_at_netload_peak:.1f} $/MWh\n'
    info_text += f'Price Peak: {price_peak_value:.1f} $/MWh\n'
    info_text += f'Hour Offset: {abs(netload_peak_hour - price_peak_hour)}h'
    
    ax.text(0.98, 0.95, info_text, 
            transform=ax.transAxes, fontsize=8, 
            verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.7))

plt.tight_layout()
plt.savefig('figures/netload_load_price_comparison.png', dpi=300, bbox_inches='tight')
print("[OK] Plot saved to figures/netload_load_price_comparison.png")

# Print detailed analysis
print("\n" + "="*110)
print("NET LOAD, LOAD, AND REAL-TIME PRICE ANALYSIS - 7 SELECTED DAYS")
print("="*110)
print(f"{'Date':<15} {'Net Load Peak':<20} {'Price at NL Peak':<20} {'Price Peak':<18} {'NL-Price Corr':<15}")
print("-"*110)

for date in selected_dates:
    day_data = df[df['date'] == date]
    
    netload_peak_idx = day_data['NET_LOAD'].idxmax()
    price_peak_idx = day_data['RTM_PRICE_NORTH'].idxmax()
    
    netload_peak_time = day_data.loc[netload_peak_idx, 'datetime']
    netload_peak_value = day_data.loc[netload_peak_idx, 'NET_LOAD']
    netload_peak_hour = netload_peak_time.hour
    
    price_at_netload_peak = day_data.loc[netload_peak_idx, 'RTM_PRICE_NORTH']
    price_peak_value = day_data.loc[price_peak_idx, 'RTM_PRICE_NORTH']
    
    # Correlation within the day
    day_corr = day_data['NET_LOAD'].corr(day_data['RTM_PRICE_NORTH'])
    
    print(f"{str(date):<15} {netload_peak_value:>8.0f} MW @ {netload_peak_hour:02d}:00  "
          f"{price_at_netload_peak:>8.1f} $/MWh      {price_peak_value:>8.1f} $/MWh      "
          f"{day_corr:>6.3f}")

print("="*110)

print("\nKey Findings:")
print("  STAR   = Net Load Peak hour")
print("  DIAMOND = Load Peak hour")
print("  PENTAGON = Real-Time Market Price Peak hour")
print("\nInsights:")
print("  - Positive correlation (0.8+) suggests net load is a strong price driver")
print("  - Price peak often occurs at or near net load peak")
print("  - Higher renewable penetration (summer) = more price volatility")
print("  - Negative net load reduction during load peak = lower prices at that hour")

# Global statistics
print("\n" + "="*110)
print("GLOBAL CORRELATION ANALYSIS")
print("="*110)
print(f"Overall Net Load vs RTM Price Correlation: {df['NET_LOAD'].corr(df['RTM_PRICE_NORTH']):.4f}")

# Summer vs Winter comparison
df['month'] = df['datetime'].dt.month
summer_data = df[(df['month'] >= 6) & (df['month'] <= 9)]
winter_data = df[(df['month'] >= 12) | (df['month'] <= 3)]

print(f"\nSummer (Jun-Sep) NL-Price Correlation: {summer_data['NET_LOAD'].corr(summer_data['RTM_PRICE_NORTH']):.4f}")
print(f"Winter (Dec-Mar) NL-Price Correlation: {winter_data['NET_LOAD'].corr(winter_data['RTM_PRICE_NORTH']):.4f}")

print(f"\nAverage RTM Price Statistics:")
print(f"  Winter: ${winter_data['RTM_PRICE_NORTH'].mean():.2f}/MWh (std: ${winter_data['RTM_PRICE_NORTH'].std():.2f})")
print(f"  Summer: ${summer_data['RTM_PRICE_NORTH'].mean():.2f}/MWh (std: ${summer_data['RTM_PRICE_NORTH'].std():.2f})")
