import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')   # important for SEED VM / no display
import matplotlib.pyplot as plt

# ======================
# 1. Load dataset
# ======================
df = pd.read_csv("auto_results_client.csv")

# Keep only Case 1: client latency
df_client = df[df["case"] == "client"].copy()

# Drop rows without attempt info (just in case)
df_client = df_client[~df_client["attempt"].isna()].copy()
df_client["attempt"] = df_client["attempt"].astype(int)

# ======================
# 2. Per-attempt stats
#    (latency, attempt) → one row
# ======================
per_run = (
    df_client
    .groupby(["latency_ms", "attempt"])
    .agg(
        total=("outcome", "count"),
        ack=("outcome", lambda x: (x == "ACK").sum()),
        rst=("outcome", lambda x: (x == "RST").sum()),
        mean_seq=("seq_diff", "mean"),
        mean_react=("reaction_ms", "mean"),
    )
    .reset_index()
)

# Success rate per attempt (what % of that attempt’s packets were ACK)
per_run["success_rate"] = per_run["ack"] / per_run["total"] * 100.0

# ======================
# 3. Average over attempts per latency
#    This matches your idea:
#    “for each latency, I have 3 attempts → average them”
# ======================
latency_stats = (
    per_run
    .groupby("latency_ms")
    .agg(
        attempts=("attempt", "nunique"),
        mean_total=("total", "mean"),
        mean_ack=("ack", "mean"),
        mean_rst=("rst", "mean"),
        mean_seq=("mean_seq", "mean"),
        mean_react=("mean_react", "mean"),
        mean_success_rate=("success_rate", "mean"),
        std_success_rate=("success_rate", "std"),
    )
    .reset_index()
)

# Sort latencies nicely
latency_stats = latency_stats.sort_values("latency_ms").reset_index(drop=True)
latencies = latency_stats["latency_ms"].tolist()
x = np.arange(len(latencies))

# For the seq_diff boxplot we still want raw per-packet data
box_seq = [df_client[df_client["latency_ms"] == L]["seq_diff"] for L in latencies]

# ======================
# 4. 4-panel figure
# ======================
fig, ax = plt.subplots(2, 2, figsize=(14, 9))
fig.suptitle(
    "Case 1 — Client Latency vs TCP Hijacking Success\n"
    "(metrics averaged over attempts per latency)",
    fontsize=14,
    fontweight="bold"
)

# (1) Mean success rate per attempt (your main metric)
ax1 = ax[0, 0]
ax1.plot(latencies, latency_stats["mean_success_rate"],
         marker="o", linewidth=2)
ax1.set_xscale("log")
ax1.set_ylim(0, 105)
ax1.set_xlabel("Client latency (ms)")
ax1.set_ylabel("Mean success rate per attempt (%)")
ax1.set_title("Attacker success rate vs client latency")
ax1.grid(True, alpha=0.3)

# (2) Avg ACK / RST packets per attempt
ax2 = ax[0, 1]
ax2.bar(x, latency_stats["mean_ack"], label="ACK (success)")
ax2.bar(x, latency_stats["mean_rst"],
        bottom=latency_stats["mean_ack"],
        label="RST (fail)")
ax2.set_xticks(x)
ax2.set_xticklabels([str(int(l)) for l in latencies], rotation=45)
ax2.set_xlabel("Client latency (ms)")
ax2.set_ylabel("Average packet count per attempt")
ax2.set_title("Avg ACK / RST per attempt (by latency)")
ax2.grid(axis="y", alpha=0.3)
ax2.legend()

# (3) Mean attacker reaction time per attempt
ax3 = ax[1, 0]
ax3.plot(latencies, latency_stats["mean_react"],
         marker="s", linewidth=2)
ax3.set_xscale("log")
ax3.set_xlabel("Client latency (ms)")
ax3.set_ylabel("Mean reaction time per attempt (ms)")
ax3.set_title("Attacker reaction time vs client latency")
ax3.grid(True, alpha=0.3)

# (4) Boxplot of seq_diff for each latency (per-packet distribution)
ax4 = ax[1, 1]
ax4.boxplot(
    box_seq,
    labels=[str(int(l)) for l in latencies],
    patch_artist=True,
    boxprops=dict(facecolor="#AED6F1")
)
ax4.set_yscale("log")
ax4.set_xlabel("Client latency (ms)")
ax4.set_ylabel("Sequence difference (per packet, log scale)")
ax4.set_title("Distribution of seq_diff by latency")
ax4.grid(axis="y", alpha=0.3)

plt.tight_layout(rect=[0, 0, 1, 0.92])

# ======================
# 5. Save figure (no GUI)
# ======================
out_file = "case1_client_latency_attempt_avg.png"
plt.savefig(out_file, dpi=300)
print(f"Figure saved as: {out_file}")

# Optional: print table so you can see the exact values
print("\n=== Mean success per latency (averaged over attempts) ===")
print(latency_stats[["latency_ms", "attempts",
                     "mean_total", "mean_ack",
                     "mean_success_rate"]])
