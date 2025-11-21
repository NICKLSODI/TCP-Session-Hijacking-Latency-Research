#!/usr/bin/env python3

import sys
import os
import io
import pandas as pd
from scapy.all import rdpcap, TCP

# ============================================================
# CONFIG
# ============================================================

CSV_COLUMNS = [
    "latency_label",
    "burst_id",
    "timestamp",
    "payload_len",
    "packet_string_count",
]

APPEND_MODE = True  # Append to CSV if exists


# ============================================================
# SAFE CSV READER (Version 2 — fixes header issue)
# ============================================================

def safe_read_csv(csv_file):
    """
    Loads CSV even if corrupted:
    - Removes NULL bytes
    - Removes bad rows
    - SKIPS header row
    - Ensures exactly 5 columns
    """
    try:
        with open(csv_file, "r", encoding="latin1", errors="ignore") as f:
            raw = f.read()

        raw = raw.replace("\x00", "")

        cleaned_lines = []
        for line in raw.splitlines():
            if line.strip() == "":
                continue
            if "latency_label" in line and "burst_id" in line:
                # Skip header line
                continue
            if line.count(",") == 4:
                cleaned_lines.append(line)

        cleaned_text = "\n".join(cleaned_lines)

        df = pd.read_csv(
            io.StringIO(cleaned_text),
            header=None,
            names=CSV_COLUMNS,
            dtype={
                "latency_label": str,
                "burst_id": int,
                "timestamp": float,
                "payload_len": int,
                "packet_string_count": int,
            }
        )

        return df

    except Exception as e:
        print(f"[ERROR] Failed to load CSV safely: {e}")
        sys.exit(1)


# ============================================================
# BURST EXTRACTOR
# ============================================================

def extract_bursts(pcap_file):
    packets = rdpcap(pcap_file)
    bursts = []

    burst_id = 0

    for pkt in packets:
        if TCP in pkt and pkt[TCP].payload:

            payload_bytes = bytes(pkt[TCP].payload)
            payload_len = len(payload_bytes)
            timestamp = pkt.time

            text = payload_bytes.decode("latin1", errors="ignore")
            string_count = text.count("packet ")

            bursts.append([burst_id, timestamp, payload_len, string_count])
            burst_id += 1

    return bursts


# ============================================================
# WRITE RESULTS — header safe for append mode
# ============================================================

def write_csv(csv_file, latency_label, bursts):
    rows = []

    for (burst_id, ts, size, cnt) in bursts:
        rows.append([
            latency_label,
            burst_id,
            ts,
            size,
            cnt
        ])

    df_new = pd.DataFrame(rows, columns=CSV_COLUMNS)

    if os.path.exists(csv_file) and APPEND_MODE:
        df_prev = safe_read_csv(csv_file)
        df_all = pd.concat([df_prev, df_new], ignore_index=True)
        df_all.to_csv(csv_file, index=False, header=True)
        print(f"✓ Appended {len(rows)} rows → {csv_file}")

    else:
        df_new.to_csv(csv_file, index=False, header=True)
        print(f"✓ Created new CSV → {csv_file}")


# ============================================================
# MAIN
# ============================================================

def main():
    if len(sys.argv) < 4:
        print("\nUsage:")
        print("   python3 burst_analyzer_client-server.py <pcap> <csv> <lat_label>\n")
        sys.exit(1)

    pcap_file = sys.argv[1]
    csv_file = sys.argv[2]
    latency_label = sys.argv[3]  # KEEP STRING like "50/100"

    if not os.path.exists(pcap_file):
        print(f"[ERROR] PCAP not found: {pcap_file}")
        sys.exit(1)

    print(f"\n=== Burst Analyzer (Client–Server) ===")
    print(f"PCAP: {pcap_file}")
    print(f"CSV:  {csv_file}")
    print(f"Label: {latency_label}")

    bursts = extract_bursts(pcap_file)
    print(f"✓ Extracted bursts: {len(bursts)}")

    write_csv(csv_file, latency_label, bursts)

    print("\nDone.\n")


if __name__ == "__main__":
    main()
