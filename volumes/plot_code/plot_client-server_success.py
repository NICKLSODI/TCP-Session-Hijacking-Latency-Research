import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import sys
import re

DEFAULT_FILE = "auto_results_client-server.csv"

# -------------------------------------------------------
# PARSE latency_ms column: supports formats:
#   "50", "100/50", "0/100", "1600/0", etc.
# -------------------------------------------------------
def parse_latency(value):
    value = str(value).strip()

    if "/" in value:
        a, b = value.split("/")
        try:
            a = int(a)
            b = int(b)
            return a, b
        except:
            return np.nan, np.nan
    else:
        try:
            v = int(value)
            return v, 0
        except:
            return np.nan, np.nan


def unified_latency_label(a, b):
    if b == 0:
        return str(a)
    else:
        return f"{a}/{b}"


def unified_latency_numeric(a, b):
    # For sorting on plots, convert combined latency into combined weight
    return a + b * 1.1
    # multiplying server by 1.1 ensures order 100/50 vs 50/100 still stays distinct


# -------------------------------------------------------
# LOAD CSV
# -------------------------------------------------------
if len(sys.argv) == 1:
    csv_file = DEFAULT_FILE
    print(f"Using default file: {csv_file}")
else:
    csv_file = sys.argv[1]

if not os.path.exists(csv_file):
    print(f"CSV not found → {csv_file}")
    sys.exit(1)

df = pd.read_csv(csv_file)

# Drop invalid rows
df = df.dropna(subset=["latency_ms"])

# -------------------------------------------------------
# APPLY PARSER
# -------------------------------------------------------
parsed = df["latency_ms"].apply(parse_latency)
df["client_lat"] = parsed.apply(lambda x: x[0])
df["server_lat"] = parsed.apply(lambda x: x[1])

df["latency_label"] = df.apply(lambda r: unified_latency_label(r.client_lat, r.server_lat), axis=1)
df["latency_value"] = df.apply(lambda r: unified_latency_numeric(r.client_lat, r.server_lat), axis=1)

# Remove rows that failed parsing
df = df.dropna(subset=["client_lat", "server_lat"])

df["client_lat"] = df["client_lat"].astype(int)
df["server_lat"] = df["server_lat"].astype(int)

# -------------------------------------------------------
# ATTEMPT column (fallback if not in CSV)
# -------------------------------------------------------
if "attempt" not in df.columns:
    df["attempt"] = df.groupby("latency_label").cumcount() // 300 + 1

df["attempt"] = df["attempt"].astype(int)

# -------------------------------------------------------
# PER ATTEMPT METRICS
# -------------------------------------------------------
per_attempt = (
    df.groupby(["latency_label", "latency_value", "attempt"])
    .agg(
        ack=("outcome", lambda x: (x == "ACK").count()),
        seq_mean=("seq_diff", "mean"),
        react_mean=("reaction_ms", "mean"),
    )
    .reset_index()
)

# -------------------------------------------------------
# PER LATENCY METRICS
# -------------------------------------------------------
lat_stats = (
    per_attempt.groupby(["latency_label", "latency_value"])
    .agg(
        ack_mean=("ack", "mean"),
        seq_mean=("seq_mean", "mean"),
        react_mean=("react_mean", "mean"),
    )
    .reset_index()
)

# Sort by numeric latency
lat_stats = lat_stats.sort_values("latency_value")

# -------------------------------------------------------
# BUILD BOX PLOT DATA
# -------------------------------------------------------
box_values = []
box_labels = []

for label in lat_stats["latency_label"]:
    seq_list = df[df["latency_label"] == label]["seq_diff"].dropna()
    if len(seq_list) > 0:
        box_values.append(seq_list)
        box_labels.append(label)

# -------------------------------------------------------
# PLOT
# -------------------------------------------------------
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#666",
    "font.size": 11
})

fig, ax = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle("TCP Hijacking Success — Combined Latency Cases", fontsize=16, fontweight="bold")

# (1) ACK success
ax1 = ax[0, 0]
ax1.plot(lat_stats["latency_label"], lat_stats["ack_mean"], "o-", color="#3A7DFF")
ax1.set_title("Average Successful Hijacks (ACK count)")
ax1.set_ylabel("ACK (per 300)")
ax1.grid(True, alpha=0.3)
ax1.set_xticklabels(lat_stats["latency_label"], rotation=45)

# (2) seq_diff mean
ax2 = ax[0, 1]
ax2.plot(lat_stats["latency_label"], lat_stats["seq_mean"], "o-", color="#9D4EDD")
ax2.set_ylabel("Mean seq_diff")
ax2.set_title("seq_diff vs Latency")
ax2.grid(True, alpha=0.3)
ax2.set_xticklabels(lat_stats["latency_label"], rotation=45)

# (3) reaction time
ax3 = ax[1, 0]
ax3.plot(lat_stats["latency_label"], lat_stats["react_mean"], "s-", color="#FF9F1C")
ax3.set_title("Mean Reaction Time")
ax3.set_ylabel("Reaction (ms)")
ax3.grid(True, alpha=0.3)
ax3.set_xticklabels(lat_stats["latency_label"], rotation=45)

# (4) Boxplot seq_diff
ax4 = ax[1, 1]
ax4.boxplot(
    box_values,
    labels=box_labels,
    patch_artist=True,
    boxprops=dict(facecolor="#E3F2FF", color="#3A7DFF"),
    medianprops=dict(color="#003A99")
)
ax4.set_yscale("log")
ax4.set_title("Distribution of seq_diff (log scale)")
ax4.grid(axis="y", alpha=0.3)

plt.tight_layout(rect=[0, 0, 1, 0.93])
plt.savefig("combined_latency_results.png", dpi=300)
print("Saved: combined_latency_results.png")
