import pandas as pd
import matplotlib.pyplot as plt
import sys
import os

# ==========================================
#   Burst Visualization (Pretty Edition)
#   Default file: /mnt/data/server_bursts.csv
# ==========================================

DEFAULT_FILE = "server_bursts.csv"

# Global styling (matplotlib only)
plt.rcParams.update({
    "figure.figsize": (8, 5),
    "axes.grid": True,
    "grid.alpha": 0.25,
    "font.size": 11,
    "axes.edgecolor": "#555555",
    "axes.labelcolor": "#222222",
    "xtick.color": "#444444",
    "ytick.color": "#444444",
    "axes.titleweight": "semibold",
})

def save_pretty_plot(filename):
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    print(f"✓ Saved: {filename}\n")
    plt.close()


def main(csv_file):
    try:
        df = pd.read_csv(csv_file)
    except UnicodeDecodeError:
        print("⚠ CSV contains non-UTF8 characters. Retrying with latin-1...")
        df = pd.read_csv(csv_file, encoding='latin-1', engine='python')

    df['latency_label'] = pd.to_numeric(df['latency_label'], errors='coerce')

    # ===========================================================
    # 1. Average Payload Size vs Latency
    # ===========================================================
    avg_payload = df.groupby('latency_label')['payload_len'].mean()

    plt.plot(avg_payload.index, avg_payload.values, marker="o", linewidth=1.5)
    plt.xlabel("Latency (ms)")
    plt.ylabel("Average Payload Length (bytes)")
    plt.title("Average Burst Payload Size vs Latency")
    save_pretty_plot("burst_avg_payload.png")

    # ===========================================================
    # 2. Scatter: Individual Burst Sizes
    # ===========================================================
    plt.scatter(df['latency_label'], df['payload_len'], s=12, alpha=0.7)
    plt.xlabel("Latency (ms)")
    plt.ylabel("Payload Length (bytes)")
    plt.title("Burst Payload Distribution Across Latencies")
    save_pretty_plot("burst_scatter.png")

    # ===========================================================
    # 3. String Count Trend
    # ===========================================================
    avg_str = df.groupby('latency_label')['packet_string_count'].mean()

    plt.plot(avg_str.index, avg_str.values, marker="s", linewidth=1.5)
    plt.xlabel("Latency (ms)")
    plt.ylabel("Avg. Packet String Count")
    plt.title("Average String Count per Burst vs Latency")
    save_pretty_plot("burst_string_count.png")

    # ===========================================================
    # 4. Burst Size Growth (Payload vs String count)
    # ===========================================================
    plt.scatter(df['packet_string_count'], df['payload_len'], s=15, alpha=0.7)
    plt.xlabel("Packet String Count")
    plt.ylabel("Payload Length (bytes)")
    plt.title("Relationship: String Count vs Burst Payload Size")
    save_pretty_plot("burst_relationship.png")

    print("✨ All plots generated successfully!\n")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        csv_file = DEFAULT_FILE
        print(f"Using default file: {csv_file}")
    else:
        csv_file = sys.argv[1]

    if not os.path.exists(csv_file):
        print(f"Error: File not found → {csv_file}")
        sys.exit(1)

    main(csv_file)
