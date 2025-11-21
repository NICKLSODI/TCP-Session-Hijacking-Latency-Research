import pandas as pd
import matplotlib.pyplot as plt
import sys
import os

# ==========================================
#   Burst Visualization Script (Client–Server)
#   Default CSV: client-server_bursts.csv
# ==========================================

DEFAULT_FILE = "client-server_bursts.csv"

def main(csv_file):
    # Load CSV
    df = pd.read_csv(csv_file)

    # latency_label stays STRING (e.g., "50/100", "100/0")
    df["latency_label"] = df["latency_label"].astype(str)

    # Sort labels alphabetically for consistent plotting
    df = df.sort_values("latency_label")

    # ===========================================================
    # 1. Average Payload Size vs Latency
    # ===========================================================
    avg_payload = df.groupby("latency_label")["payload_len"].mean()

    plt.figure(figsize=(9, 5))
    plt.plot(avg_payload.index, avg_payload.values, marker="o")
    plt.xlabel("Latency (client/server ms)")
    plt.ylabel("Average Payload Length (bytes)")
    plt.title("Average Burst Payload Size vs Client–Server Latency")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("cs_burst_avg_payload.png")
    print("✓ Saved: cs_burst_avg_payload.png")

    # ===========================================================
    # 2. Scatter: Individual Burst Sizes vs Latency
    # ===========================================================
    plt.figure(figsize=(9, 5))
    plt.scatter(df["latency_label"], df["payload_len"], s=10, alpha=0.7)
    plt.xlabel("Latency (client/server ms)")
    plt.ylabel("Payload Length (bytes)")
    plt.title("Burst Payload Distribution Across Client–Server Latencies")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("cs_burst_scatter.png")
    print("✓ Saved: cs_burst_scatter.png")

    # ===========================================================
    # 3. Average String Count vs Latency
    # ===========================================================
    avg_str = df.groupby("latency_label")["packet_string_count"].mean()

    plt.figure(figsize=(9, 5))
    plt.plot(avg_str.index, avg_str.values, marker="s")
    plt.xlabel("Latency (client/server ms)")
    plt.ylabel("Average Packet String Count")
    plt.title("Average String Count Per Burst vs Client–Server Latency")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("cs_burst_string_count.png")
    print("✓ Saved: cs_burst_string_count.png")

    print("\n✨ Done! All client–server graphs generated.\n")


if __name__ == "__main__":
    # If no argument given, use default
    if len(sys.argv) == 1:
        csv_file = DEFAULT_FILE
        print(f"Using default file: {csv_file}")
    else:
        csv_file = sys.argv[1]

    # Validate file
    if not os.path.exists(csv_file):
        print(f"Error: File not found → {csv_file}")
        sys.exit(1)

    main(csv_file)
