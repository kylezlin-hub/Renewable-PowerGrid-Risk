"""
Create supplementary correlation and scatter plots
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import linregress

# Load data
df = pd.read_csv('data/processed/hourly_load_renewable_merged_with_prices.csv')
df['datetime'] = pd.to_datetime(df['datetime'])

# Add seasonal labels
df['month'] = df['datetime'].dt.month
df['season'] = pd.cut(df['month'], bins=[0, 3, 6, 9, 12], 
                       labels=['Winter', 'Spring', 'Summer', 'Fall'])

# Create figure with multiple subplots
fig = plt.figure(figsize=(16, 10))
gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)

# 1. Scatter plot: Net Load vs Price (colored by season)
ax1 = fig.add_subplot(gs[0, 0])
for season, color in zip(['Winter', 'Spring', 'Summer', 'Fall'], 
                          ['blue', 'green', 'red', 'orange']):
    season_data = df[df['season'] == season]
    ax1.scatter(season_data['NET_LOAD'], season_data['RTM_PRICE_NORTH'], 
               alpha=0.3, s=10, label=season, color=color)

# Add regression line
slope, intercept, r_value, p_value, std_err = linregress(df['NET_LOAD'], df['RTM_PRICE_NORTH'])
x_line = np.array([df['NET_LOAD'].min(), df['NET_LOAD'].max()])
y_line = slope * x_line + intercept
ax1.plot(x_line, y_line, 'k--', linewidth=2.5, label=f'R² = {r_value**2:.3f}')

ax1.set_xlabel('Net Load (MW)', fontsize=11, fontweight='bold')
ax1.set_ylabel('Real-Time Price ($/MWh)', fontsize=11, fontweight='bold')
ax1.set_title('Net Load vs Real-Time Price\n(All Hours, 2023-2026)', fontsize=12, fontweight='bold')
ax1.legend(loc='upper left', fontsize=9)
ax1.grid(True, alpha=0.3)

# 2. Correlation heatmap by month
ax2 = fig.add_subplot(gs[0, 1])
monthly_corr = []
for month in range(1, 13):
    month_data = df[df['month'] == month]
    corr = month_data['NET_LOAD'].corr(month_data['RTM_PRICE_NORTH'])
    monthly_corr.append(corr)

months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
colors_hm = ['blue' if m in [1,2,3,12] else 'orange' if m in [3,4,5] 
             else 'red' if m in [6,7,8,9] else 'yellow' for m in range(1,13)]
bars = ax2.bar(months, monthly_corr, color=colors_hm, alpha=0.7, edgecolor='black', linewidth=1.5)
ax2.set_ylabel('Correlation Coefficient', fontsize=11, fontweight='bold')
ax2.set_title('Net Load-Price Correlation by Month', fontsize=12, fontweight='bold')
ax2.set_ylim([0.6, 1.0])
ax2.grid(True, alpha=0.3, axis='y')
ax2.axhline(y=0.812, color='red', linestyle='--', linewidth=2, label='Overall Avg: 0.812')
ax2.legend()

# 3. Price distribution by season
ax3 = fig.add_subplot(gs[0, 2])
season_prices = [df[df['season'] == s]['RTM_PRICE_NORTH'].values for s in ['Winter', 'Spring', 'Summer', 'Fall']]
bp = ax3.boxplot(season_prices, labels=['Winter', 'Spring', 'Summer', 'Fall'],
                  patch_artist=True, showmeans=True)
for patch, color in zip(bp['boxes'], ['blue', 'green', 'red', 'orange']):
    patch.set_facecolor(color)
    patch.set_alpha(0.5)
ax3.set_ylabel('Real-Time Price ($/MWh)', fontsize=11, fontweight='bold')
ax3.set_title('Price Distribution by Season', fontsize=12, fontweight='bold')
ax3.grid(True, alpha=0.3, axis='y')

# 4. Hourly heatmap: Net Load variation by hour and month
ax4 = fig.add_subplot(gs[1, 0])
df['hour'] = df['datetime'].dt.hour
netload_heatmap = df.pivot_table(values='NET_LOAD', index='hour', columns='month', aggfunc='mean')
im = ax4.imshow(netload_heatmap.values, aspect='auto', cmap='RdYlGn_r', interpolation='nearest')
ax4.set_xlabel('Month', fontsize=11, fontweight='bold')
ax4.set_ylabel('Hour of Day', fontsize=11, fontweight='bold')
ax4.set_title('Average Net Load Heatmap\n(Hour × Month)', fontsize=12, fontweight='bold')
ax4.set_xticks(range(12))
ax4.set_xticklabels(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
ax4.set_yticks(range(0, 24, 2))
plt.colorbar(im, ax=ax4, label='Net Load (MW)')

# 5. Hourly heatmap: Price variation by hour and month
ax5 = fig.add_subplot(gs[1, 1])
price_heatmap = df.pivot_table(values='RTM_PRICE_NORTH', index='hour', columns='month', aggfunc='mean')
im = ax5.imshow(price_heatmap.values, aspect='auto', cmap='YlOrRd', interpolation='nearest')
ax5.set_xlabel('Month', fontsize=11, fontweight='bold')
ax5.set_ylabel('Hour of Day', fontsize=11, fontweight='bold')
ax5.set_title('Average Real-Time Price Heatmap\n(Hour × Month)', fontsize=12, fontweight='bold')
ax5.set_xticks(range(12))
ax5.set_xticklabels(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
ax5.set_yticks(range(0, 24, 2))
plt.colorbar(im, ax=ax5, label='Price ($/MWh)')

# 6. Net Load reduction impact
ax6 = fig.add_subplot(gs[1, 2])
df['load_reduction_pct'] = 100 * (1 - df['NET_LOAD'] / df['ERCOT.LOAD'])
load_red_heatmap = df.pivot_table(values='load_reduction_pct', index='hour', columns='month', aggfunc='mean')
im = ax6.imshow(load_red_heatmap.values, aspect='auto', cmap='Greens', interpolation='nearest')
ax6.set_xlabel('Month', fontsize=11, fontweight='bold')
ax6.set_ylabel('Hour of Day', fontsize=11, fontweight='bold')
ax6.set_title('Renewable Offset %\n(How much renewables reduce load)', fontsize=12, fontweight='bold')
ax6.set_xticks(range(12))
ax6.set_xticklabels(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
ax6.set_yticks(range(0, 24, 2))
cbar = plt.colorbar(im, ax=ax6, label='Reduction (%)')

fig.suptitle('Net Load, Real-Time Price, and Renewable Penetration Analysis', 
             fontsize=16, fontweight='bold', y=0.995)

plt.savefig('figures/netload_price_correlation_analysis.png', dpi=300, bbox_inches='tight')
print("[OK] Correlation analysis plot saved to figures/netload_price_correlation_analysis.png")

# Print statistics
print("\n" + "="*90)
print("MONTHLY CORRELATION AND STATISTICS")
print("="*90)
print(f"{'Month':<12} {'Correlation':<15} {'Avg Net Load':<18} {'Avg Price':<15} {'Renewable %':<12}")
print("-"*90)

for i, month in enumerate(range(1, 13)):
    month_data = df[df['month'] == month]
    corr = month_data['NET_LOAD'].corr(month_data['RTM_PRICE_NORTH'])
    avg_netload = month_data['NET_LOAD'].mean()
    avg_price = month_data['RTM_PRICE_NORTH'].mean()
    avg_reduction = (1 - month_data['NET_LOAD'] / month_data['ERCOT.LOAD']).mean() * 100
    
    print(f"{months[i]:<12} {corr:>6.3f}         {avg_netload:>10.0f} MW      "
          f"${avg_price:>6.1f}/MWh      {avg_reduction:>5.1f}%")

print("="*90)
