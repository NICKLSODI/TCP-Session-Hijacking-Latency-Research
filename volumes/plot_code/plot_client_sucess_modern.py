import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ------------------------------
# Load CSV (Case 1 only)
# ------------------------------
df = pd.read_csv("auto_results_client.csv")
df_client = df[df["case"] == "client"].copy()
df_client = df_client.dropna(subset=["attempt"])
df_client["attempt"] = df_client["attempt"].astype(int)

# ------------------------------
# Fixed latency order (required!)
# ------------------------------
fixed_latencies = [0, 50, 100, 200, 400, 800, 1600, 3200, 6400, 12800]

# ------------------------------
# Per-attempt metrics (3 attempts per latency)
# ------------------------------
per_run = (
    df_client.groupby(["latency_ms", "attempt"])
    .agg(
        total=("outcome", "count"),       # rows in CSV (successful forged packets)
        ack=("outcome", lambda x: (x == "ACK").sum()), 
        rst=("outcome", lambda x: (x == "RST").sum()),
        mean_seq=("seq_diff", "mean"),
        mean_react=("reaction_ms", "mean"),
    )
    .reset_index()
)

# Per-latency mean statistics (avg over 3 attempts)
lat_stats = (
    per_run.groupby("latency_ms")
    .agg(
        attempts=("attempt", "nunique"),
        ack_mean=("ack", "mean"),
        seq_mean=("mean_seq", "mean"),
        react_mean=("mean_react", "mean"),
    )
    .reset_index()
)

# Reindex in fixed latency order
lat_stats = lat_stats.set_index("latency_ms").reindex(fixed_latencies).reset_index()

x = np.arange(len(fixed_latencies))

# For boxplot: raw per-packet seq_diff
box_seq = [df_client[df_client["latency_ms"] == L]["seq_diff"] for L in fixed_latencies]

# ------------------------------
# Flat UI Modern Style
# ------------------------------
plt.rcParams.update({
    "axes.edgecolor": "#666666",
    "axes.labelcolor": "#333333",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "xtick.color": "#444444",
    "ytick.color": "#444444",
    "font.size": 11,
    "font.family": "DejaVu Sans",
    "grid.color": "#DDDDDD",
    "grid.linewidth": 0.6,
})

C_BLUE   = "#3A7DFF"
C_PURPLE = "#9D4EDD"
C_ORANGE = "#FF9F1C"
C_CYAN   = "#39D2C0"

fig, ax = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle(
    "TCP Session Hijacking — Client-Side Latency Effects (Case 1)\n"
    "Each attempt = 300 packets sent by client",
    fontsize=16, fontweight="bold"
)

# ------------------------------
# (1) Avg ACK count per attempt out of 300
# ------------------------------
ax1 = ax[0, 0]
bar = ax1.bar(x, lat_stats["ack_mean"], color=C_BLUE, width=0.55)

ax1.set_xticks(x)
ax1.set_xticklabels([str(l) for l in fixed_latencies], rotation=45)
ax1.set_title("Average Successful Hijacked Packets per Attempt")
ax1.set_xlabel("Client Latency (ms)")
ax1.set_ylabel("Successful ACKs (out of 300)")

ax1.grid(axis="y", alpha=0.25)

# Label each bar with "xxx / 300"
for i, v in enumerate(lat_stats["ack_mean"]):
    ax1.text(i, v + 3, f"{v:.1f}/300", ha="center", fontsize=9)

# ------------------------------
# (2) Mean Sequence Difference
# ------------------------------
ax2 = ax[0, 1]
ax2.plot(
    fixed_latencies, lat_stats["seq_mean"],
    marker="o", markersize=5, color=C_PURPLE, linewidth=2
)
ax2.set_xscale("log")
ax2.set_title("Mean Sequence Difference vs Latency")
ax2.set_xlabel("Client Latency (ms)")
ax2.set_ylabel("Mean seq_diff")
ax2.grid(True, alpha=0.25)

# ------------------------------
# (3) Reaction Time per attempt
# ------------------------------
ax3 = ax[1, 0]
ax3.plot(
    fixed_latencies, lat_stats["react_mean"],
    marker="s", markersize=5, color=C_ORANGE, linewidth=2
)
ax3.set_xscale("log")
ax3.set_title("Mean Attacker Reaction Time vs Latency")
ax3.set_xlabel("Client Latency (ms)")
ax3.set_ylabel("Reaction Time (ms)")
ax3.grid(True, alpha=0.25)

# ------------------------------
# (4) Boxplot for seq_diff
# ------------------------------
ax4 = ax[1, 1]
ax4.boxplot(
    box_seq,
    labels=[str(l) for l in fixed_latencies],
    patch_artist=True,
    boxprops=dict(facecolor="#E3F2FF", color="#4A90E2"),
    medianprops=dict(color="#0A47A3", linewidth=2)
)
ax4.set_yscale("log")
ax4.set_title("Sequence Difference Distribution (log-scale)")
ax4.set_xlabel("Client Latency (ms)")
ax4.set_ylabel("seq_diff")
ax4.grid(axis="y", alpha=0.25)

plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.savefig("case1_flatUI_clean_v2.png", dpi=300, bbox_inches="tight")

print("Saved: case1_flatUI_clean_v2.png")
