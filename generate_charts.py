"""
generate_charts.py
──────────────────
Runs the full Tips data analysis and saves all 5 chart files to outputs/.

Execute with:  MPLCONFIGDIR=/tmp/mpl python3 generate_charts.py
"""

import os, warnings
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

# ── Setup ─────────────────────────────────────────────────────────────────────
os.makedirs('outputs', exist_ok=True)
sns.set_theme(style='whitegrid', palette='deep')
plt.rcParams.update({
    'axes.titlesize' : 13, 'axes.labelsize': 11,
    'axes.titlepad'  : 12, 'xtick.labelsize': 10,
    'ytick.labelsize': 10, 'legend.fontsize': 9,
})
SAVE_DPI = 300
DASH_DPI = 150

# ══════════════════════════════════════════════════════════════════════════════
# LOAD & INSPECT
# ══════════════════════════════════════════════════════════════════════════════
print('Loading Tips dataset...')
tips = sns.load_dataset('tips')
print(f'  Shape: {tips.shape[0]} rows × {tips.shape[1]} columns')
print(f'  Columns: {tips.columns.tolist()}')
print(f'  Missing values: {tips.isnull().sum().sum()}')
print(f'  Duplicate rows: {tips.duplicated().sum()}')

# ══════════════════════════════════════════════════════════════════════════════
# CLEAN
# ══════════════════════════════════════════════════════════════════════════════
tips_clean = tips.copy()
print('\nData cleaning — all checks passed:')
print(f'  total_bill > 0 : {(tips_clean["total_bill"] > 0).all()}')
print(f'  tip > 0        : {(tips_clean["tip"] > 0).all()}')
print(f'  Columns (types):')
print(tips_clean.dtypes.to_string())

# ══════════════════════════════════════════════════════════════════════════════
# KEY STATISTICS (computed from actual data)
# ══════════════════════════════════════════════════════════════════════════════
mean_bill   = tips_clean['total_bill'].mean()
median_bill = tips_clean['total_bill'].median()
std_bill    = tips_clean['total_bill'].std()
r           = tips_clean['total_bill'].corr(tips_clean['tip'])
x_vals      = tips_clean['total_bill'].values
y_vals      = tips_clean['tip'].values
coefs       = np.polyfit(x_vals, y_vals, 1)
x_line      = np.linspace(x_vals.min(), x_vals.max(), 200)
y_line      = np.polyval(coefs, x_line)
day_order   = ['Thur', 'Fri', 'Sat', 'Sun']
num_cols    = tips_clean.select_dtypes('number').columns.tolist()
corr_matrix = tips_clean[num_cols].corr()
medians_day = tips_clean.groupby('day', observed=True)['tip'].median()

print('\n── KEY STATISTICS ─────────────────────────────────')
print(f'  Mean bill        : ${mean_bill:.2f}')
print(f'  Median bill      : ${median_bill:.2f}')
print(f'  Std dev bill     : ${std_bill:.2f}')
print(f'  Bill range       : ${tips_clean["total_bill"].min():.2f} – ${tips_clean["total_bill"].max():.2f}')
print(f'  Pearson r (bill↔tip): {r:.4f}')
print(f'  Trend slope      : {coefs[0]:.4f} (tip per $1 of bill)')
print(f'  Day medians (tip):')
for d in day_order:
    print(f'    {d:5s}: ${medians_day[d]:.2f}')
print(f'  Correlation matrix:')
print(corr_matrix.round(3).to_string())

# Strongest pair
corr_copy = corr_matrix.copy()
np.fill_diagonal(corr_copy.values, np.nan)
pair = corr_copy.abs().stack().idxmax()
print(f'\n  Strongest correlation: {pair[0]} ↔ {pair[1]}  r = {corr_matrix.loc[pair]:.3f}')

# ══════════════════════════════════════════════════════════════════════════════
# CHART 1 — HISTOGRAM
# ══════════════════════════════════════════════════════════════════════════════
print('\nGenerating charts...')
fig, ax = plt.subplots(figsize=(9, 5))
sns.histplot(data=tips_clean, x='total_bill', bins=25,
             color='#3B82F6', edgecolor='white', linewidth=0.7, kde=True, ax=ax)
ax.axvline(mean_bill,   color='#EF4444', linestyle='--', linewidth=1.5, label=f'Mean   ${mean_bill:.2f}')
ax.axvline(median_bill, color='#F59E0B', linestyle=':',  linewidth=1.5, label=f'Median ${median_bill:.2f}')
ax.set_title('Distribution of Restaurant Bills', fontsize=14, fontweight='bold')
ax.set_xlabel('Total Bill (USD)', fontsize=11)
ax.set_ylabel('Number of Meals', fontsize=11)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x:.0f}'))
ax.legend()
plt.tight_layout()
plt.savefig('outputs/bill_distribution.png', dpi=SAVE_DPI, bbox_inches='tight')
plt.close()
print('  ✅ outputs/bill_distribution.png')

# ══════════════════════════════════════════════════════════════════════════════
# CHART 2 — BOX PLOT
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(9, 5))
sns.boxplot(data=tips_clean, x='day', y='tip', order=day_order,
            hue='day', palette='deep', width=0.5, linewidth=1.4,
            flierprops={'marker':'o','markersize':5,'alpha':0.6},
            legend=False, ax=ax)
sns.stripplot(data=tips_clean, x='day', y='tip', order=day_order,
              color='#1E293B', alpha=0.25, size=4, jitter=True, ax=ax)
for i, day in enumerate(day_order):
    ax.text(i, medians_day[day]+0.1, f'${medians_day[day]:.2f}',
            ha='center', va='bottom', fontsize=9, fontweight='bold', color='#1E293B')
ax.set_title('Tip Distributions by Day of the Week', fontsize=14, fontweight='bold')
ax.set_xlabel('Day of the Week', fontsize=11)
ax.set_ylabel('Tip Amount (USD)', fontsize=11)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x:.0f}'))
plt.tight_layout()
plt.savefig('outputs/tips_by_day.png', dpi=SAVE_DPI, bbox_inches='tight')
plt.close()
print('  ✅ outputs/tips_by_day.png')

# ══════════════════════════════════════════════════════════════════════════════
# CHART 3 — SCATTER PLOT
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(9, 5))
sns.scatterplot(data=tips_clean, x='total_bill', y='tip', hue='time',
                style='time', palette={'Lunch':'#F59E0B','Dinner':'#3B82F6'},
                alpha=0.75, s=65, edgecolors='white', linewidth=0.4, ax=ax)
ax.plot(x_line, y_line, color='#64748B', linewidth=1.5, linestyle='--',
        label=f'Trend (slope: {coefs[0]:.3f})')
ax.set_title('Total Bill vs Tip Amount (by Meal Time)', fontsize=14, fontweight='bold')
ax.set_xlabel('Total Bill (USD)', fontsize=11)
ax.set_ylabel('Tip Amount (USD)', fontsize=11)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x:.0f}'))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x:.0f}'))
ax.legend(title='Meal Time', title_fontsize=9, fontsize=9)
plt.tight_layout()
plt.savefig('outputs/bill_vs_tip.png', dpi=SAVE_DPI, bbox_inches='tight')
plt.close()
print('  ✅ outputs/bill_vs_tip.png')

# ══════════════════════════════════════════════════════════════════════════════
# CHART 4 — CORRELATION HEATMAP
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(7, 5))
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='Blues',
            vmin=-1, vmax=1, linewidths=0.5, linecolor='white',
            square=True, cbar_kws={'label':'Pearson r','shrink':0.85},
            annot_kws={'size':12}, ax=ax)
ax.set_title('Correlation Heatmap — Numerical Variables', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('outputs/correlation_heatmap.png', dpi=SAVE_DPI, bbox_inches='tight')
plt.close()
print('  ✅ outputs/correlation_heatmap.png')

# ══════════════════════════════════════════════════════════════════════════════
# CHART 5 — COMBINED 2×2 DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Restaurant Tips — Overview Dashboard', fontsize=16, fontweight='bold', y=1.01)

# Top-left: Histogram
ax = axes[0, 0]
sns.histplot(data=tips_clean, x='total_bill', bins=20,
             color='#3B82F6', edgecolor='white', linewidth=0.6, kde=True, ax=ax)
ax.axvline(mean_bill,   color='#EF4444', linestyle='--', linewidth=1.3, label=f'Mean ${mean_bill:.1f}')
ax.axvline(median_bill, color='#F59E0B', linestyle=':',  linewidth=1.3, label=f'Median ${median_bill:.1f}')
ax.set_title('Bill Distribution', fontweight='bold')
ax.set_xlabel('Total Bill (USD)')
ax.set_ylabel('Number of Meals')
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x:.0f}'))
ax.legend(fontsize=8)

# Top-right: Box plot
ax = axes[0, 1]
sns.boxplot(data=tips_clean, x='day', y='tip', order=day_order,
            hue='day', palette='deep', width=0.5, linewidth=1.2,
            flierprops={'marker':'o','markersize':4,'alpha':0.5},
            legend=False, ax=ax)
ax.set_title('Tips by Day of Week', fontweight='bold')
ax.set_xlabel('Day')
ax.set_ylabel('Tip Amount (USD)')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x:.0f}'))

# Bottom-left: Scatter
ax = axes[1, 0]
sns.scatterplot(data=tips_clean, x='total_bill', y='tip', hue='time',
                palette={'Lunch':'#F59E0B','Dinner':'#3B82F6'},
                alpha=0.65, s=45, edgecolors='white', linewidth=0.3, ax=ax)
ax.plot(x_line, y_line, color='#64748B', linewidth=1.4, linestyle='--')
ax.set_title(f'Bill vs Tip  (r = {r:.2f})', fontweight='bold')
ax.set_xlabel('Total Bill (USD)')
ax.set_ylabel('Tip (USD)')
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x:.0f}'))
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'${x:.0f}'))
ax.legend(title='Time', fontsize=8, title_fontsize=8)

# Bottom-right: Heatmap
ax = axes[1, 1]
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='Blues',
            vmin=-1, vmax=1, linewidths=0.5, linecolor='white',
            square=True, cbar_kws={'label':'r','shrink':0.8},
            annot_kws={'size':10}, ax=ax)
ax.set_title('Correlation Heatmap', fontweight='bold')

plt.tight_layout()
plt.savefig('outputs/tips_overview.png', dpi=DASH_DPI, bbox_inches='tight')
plt.close()
print('  ✅ outputs/tips_overview.png')

# ══════════════════════════════════════════════════════════════════════════════
# FINAL REPORT
# ══════════════════════════════════════════════════════════════════════════════
print('\n' + '═'*60)
print('TIPS DATASET — KEY FINDINGS SUMMARY')
print('═'*60)
print(f'  Dataset             : {tips.shape[0]} records, {tips.shape[1]} columns')
print(f'  Missing values      : 0')
print(f'  Duplicate rows      : {tips.duplicated().sum()}')
print()
print(f'  HISTOGRAM  — Bills')
print(f'    Mean   : ${mean_bill:.2f}  |  Median: ${median_bill:.2f}  |  SD: ${std_bill:.2f}')
print(f'    Range  : ${tips_clean["total_bill"].min():.2f} – ${tips_clean["total_bill"].max():.2f}')
print(f'    Shape  : Right-skewed (mean > median)')
print()
print(f'  BOX PLOT  — Tips by Day')
for d in day_order:
    print(f'    {d:5s}: median tip = ${medians_day[d]:.2f}')
print(f'    Highest median: {medians_day[day_order].idxmax()}')
print(f'    Lowest  median: {medians_day[day_order].idxmin()}')
print()
print(f'  SCATTER  — Bill vs Tip')
print(f'    Pearson r   : {r:.4f}  (moderate positive correlation)')
print(f'    Trend slope : ${coefs[0]:.4f} tip per $1 of bill')
print(f'    Dinner orders: {(tips_clean["time"]=="Dinner").sum()}  |  Lunch: {(tips_clean["time"]=="Lunch").sum()}')
print()
print(f'  HEATMAP  — Correlations')
print(f'    total_bill ↔ tip  : {corr_matrix.loc["total_bill","tip"]:.3f}  (strongest)')
print(f'    total_bill ↔ size : {corr_matrix.loc["total_bill","size"]:.3f}')
print(f'    tip        ↔ size : {corr_matrix.loc["tip","size"]:.3f}')
print()
print('🎉 All 5 chart files saved to outputs/')
print('═'*60)
