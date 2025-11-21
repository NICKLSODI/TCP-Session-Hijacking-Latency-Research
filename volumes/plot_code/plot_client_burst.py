import pandas as pd
import matplotlib.pyplot as plt
import sys
import os

# ==========================================
#   Client Burst Visualization Script
#   Default file: client_bursts.csv
# ==========================================

DEFAULT_FILE = "client_bursts.csv"

def main(csv_file):
    # Load CSV
    df = pd.read_csv(csv_file)

    # Ensure latency is numeric
    df['latency_label'] = pd.to_numeric(df['latency_label'], errors='coerce')

    # ===========================================================
    # 1. Average Payload Size vs Latency
    # ===========================================================
    avg_payload = df.groupby('latency_label')['payload_len'].mean()

    plt.figure(figsize=(8, 5))
    plt.plot(avg_payload.index, avg_payload.values)
    plt.xlabel("Latency (ms)")
    plt.ylabel("Average Payload Length (bytes)")
    plt.title("Client: Average Burst Payload Size vs Latency")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("client_burst_avg_payload.png")
    print("✓ Saved: client_burst_avg_payload.png")

    # ===========================================================
    # 2. Scatter: Individual Burst Sizes vs Latency
    # ===========================================================
    plt.figure(figsize=(8, 5))
    plt.scatter(df['latency_label'], df['payload_len'], s=10)
    plt.xlabel("Latency (ms)")
    plt.ylabel("Payload Length (bytes)")
    plt.title("Client: Payload Length per Burst Across Latencies")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("client_burst_scatter.png")
    print("✓ Saved: client_burst_scatter.png")

    # ===========================================================
    # 3. String Count Trend vs Latency
    # ===========================================================
    avg_str = df.groupby('latency_label')['packet_string_count'].mean()

    plt.figure(figsize=(8, 5))
    plt.plot(avg_str.index, avg_str.values)
    plt.xlabel("Latency (ms)")
    plt.ylabel("Average Packet String Count")
    plt.title("Client: String Count per Burst vs Latency")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("client_burst_string_count.png")
    print("✓ Saved: client_burst_string_count.png")

    print("\nDone! All client-side graphs generated.\n")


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
