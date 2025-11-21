
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import matplotlib
matplotlib.use('Agg')  # For VMs without display

# Read the CSV file
df = pd.read_csv('auto_results_client.csv')

# Convert latency to numeric and filter for client case
df['latency_ms'] = pd.to_numeric(df['latency_ms'])
df_client = df[df['case'] == 'client'].copy()

# Calculate detailed statistics per latency
success_by_latency = df_client.groupby('latency_ms').agg({
    'outcome': [
        ('total_packets', 'count'),
        ('ack_count', lambda x: (x == 'ACK').sum()),
        ('rst_count', lambda x: (x == 'RST').sum()),
        ('success_rate', lambda x: (x == 'ACK').sum() / len(x) * 100)
    ],
    'seq_diff': 'mean',
    'reaction_ms': 'mean'
}).reset_index()

success_by_latency.columns = ['latency_ms', 'total_packets', 'ack_count', 'rst_count', 
                               'success_rate', 'avg_seq_diff', 'avg_reaction_ms']

# Create a figure with multiple subplots
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('TCP Race Condition: Client-Side Latency Analysis (3 tests × 300 packets per latency)', 
             fontsize=16, fontweight='bold')

# 1. Stacked Bar Chart - ACK vs RST counts
ax1 = axes[0, 0]
x_pos = np.arange(len(success_by_latency))
width = 0.6
p1 = ax1.bar(x_pos, success_by_latency['ack_count'], width, 
             label='ACK (Attacker Success)', color='#27AE60', alpha=0.8)
p2 = ax1.bar(x_pos, success_by_latency['rst_count'], width, 
             bottom=success_by_latency['ack_count'],
             label='RST (Attacker Failed)', color='#E74C3C', alpha=0.8)

ax1.set_xlabel('Client Latency (ms)', fontsize=12)
ax1.set_ylabel('Packet Count', fontsize=12)
ax1.set_title('Attacker Success vs Failure by Latency', fontsize=13, fontweight='bold')
ax1.set_xticks(x_pos)
ax1.set_xticklabels([f'{int(lat)}' for lat in success_by_latency['latency_ms']], rotation=45)
ax1.legend()
ax1.grid(True, alpha=0.3, axis='y')

# Add count labels on bars
for i, (ack, rst, total) in enumerate(zip(success_by_latency['ack_count'], 
                                           success_by_latency['rst_count'],
                                           success_by_latency['total_packets'])):
    ax1.text(i, total + 5, f'{int(total)}', ha='center', va='bottom', fontweight='bold')
    if ack > 0:
        ax1.text(i, ack/2, f'{int(ack)}', ha='center', va='center', color='white', fontweight='bold')
    if rst > 0:
        ax1.text(i, ack + rst/2, f'{int(rst)}', ha='center', va='center', color='white', fontweight='bold')

# 2. Average Sequence Difference vs Latency
ax2 = axes[0, 1]
ax2.plot(success_by_latency['latency_ms'], success_by_latency['avg_seq_diff'], 
         marker='s', linewidth=2, markersize=8, color='#A23B72')
ax2.set_xlabel('Client Latency (ms)', fontsize=12)
ax2.set_ylabel('Average Sequence Difference', fontsize=12)
ax2.set_title('Sequence Number Gap vs Client Latency', fontsize=13, fontweight='bold')
ax2.grid(True, alpha=0.3)
ax2.set_xscale('log')
ax2.set_xlim(left=0.5)

# 3. Reaction Time vs Latency
ax3 = axes[1, 0]
ax3.plot(success_by_latency['latency_ms'], success_by_latency['avg_reaction_ms'], 
         marker='^', linewidth=2, markersize=8, color='#F18F01')
ax3.set_xlabel('Client Latency (ms)', fontsize=12)
ax3.set_ylabel('Average Reaction Time (ms)', fontsize=12)
ax3.set_title('Attacker Reaction Time vs Client Latency', fontsize=13, fontweight='bold')
ax3.grid(True, alpha=0.3)
ax3.set_xscale('log')
ax3.set_xlim(left=0.5)

# 4. Box plot of sequence differences by latency
ax4 = axes[1, 1]
latencies = sorted(df_client['latency_ms'].unique())
seq_diff_data = [df_client[df_client['latency_ms'] == lat]['seq_diff'].values for lat in latencies]
positions = range(len(latencies))
bp = ax4.boxplot(seq_diff_data, positions=positions, widths=0.6, patch_artist=True,
                  boxprops=dict(facecolor='#C1DBE3', alpha=0.7),
                  medianprops=dict(color='#2E86AB', linewidth=2))
ax4.set_xticks(positions)
ax4.set_xticklabels([f'{int(lat)}' for lat in latencies], rotation=45)
ax4.set_xlabel('Client Latency (ms)', fontsize=12)
ax4.set_ylabel('Sequence Difference', fontsize=12)
ax4.set_title('Sequence Difference Distribution by Latency', fontsize=13, fontweight='bold')
ax4.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig('tcp_race_analysis.png', dpi=300, bbox_inches='tight')
plt.show()

# Print summary statistics
print("\n" + "="*90)
print("TCP RACE CONDITION ANALYSIS SUMMARY")
print("="*90)
print(f"Total experiments: {len(df_client)} packets")
print(f"Latency levels tested: {len(success_by_latency)} levels")
print(f"Tests per latency: 3 rounds × ~100 packets = ~300 packets per latency level")
print("\n" + "-"*90)
print(f"{'Latency':>8} | {'Total':>7} | {'ACK':>7} | {'RST':>7} | {'Success':>10} | {'Avg Seq':>10} | {'Avg React':>11}")
print(f"{'(ms)':>8} | {'Packets':>7} | {'(Win)':>7} | {'(Lose)':>7} | {'Rate (%)':>10} | {'Diff':>10} | {'Time (ms)':>11}")
print("-"*90)
for _, row in success_by_latency.iterrows():
    print(f"{int(row['latency_ms']):>8} | "
          f"{int(row['total_packets']):>7} | "
          f"{int(row['ack_count']):>7} | "
          f"{int(row['rst_count']):>7} | "
          f"{row['success_rate']:>9.2f}% | "
          f"{row['avg_seq_diff']:>10.2f} | "
          f"{row['avg_reaction_ms']:>11.2f}")

print("\n" + "-"*90)
print("Key Findings:")
print("-"*90)
total_ack = success_by_latency['ack_count'].sum()
total_rst = success_by_latency['rst_count'].sum()
overall_success = (total_ack / (total_ack + total_rst)) * 100

print(f"  Overall Success Rate: {overall_success:.2f}% ({int(total_ack)} ACK / {int(total_ack + total_rst)} total)")
print(f"  Best Performance: {int(success_by_latency.loc[success_by_latency['success_rate'].idxmax(), 'latency_ms'])} ms latency "
      f"({success_by_latency['success_rate'].max():.2f}% success)")
print(f"  Worst Performance: {int(success_by_latency.loc[success_by_latency['success_rate'].idxmin(), 'latency_ms'])} ms latency "
      f"({success_by_latency['success_rate'].min():.2f}% success)")

# Calculate correlation
print("\n" + "-"*90)
print("Correlation Analysis:")
print("-"*90)
corr_seq = success_by_latency['latency_ms'].corr(success_by_latency['avg_seq_diff'])
corr_success = success_by_latency['latency_ms'].corr(success_by_latency['success_rate'])
print(f"  Latency vs Sequence Difference: {corr_seq:.3f}")
print(f"  Latency vs Success Rate: {corr_success:.3f}")
print("="*90)

# Additional analysis: Success rate trends
print("\n" + "-"*90)
print("Success Rate Trends:")
print("-"*90)
for i in range(len(success_by_latency) - 1):
    current = success_by_latency.iloc[i]
    next_row = success_by_latency.iloc[i + 1]
    change = next_row['success_rate'] - current['success_rate']
    arrow = "↑" if change > 0 else "↓" if change < 0 else "→"
    print(f"  {int(current['latency_ms']):>5} ms → {int(next_row['latency_ms']):>5} ms: "
          f"{arrow} {abs(change):>5.2f}% change in success rate")
print("="*90)