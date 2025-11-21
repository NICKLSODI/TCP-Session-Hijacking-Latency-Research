from scapy.all import rdpcap, TCP
import csv
import sys
import os

# ---------------------------------------------------------
# CONFIG
# ---------------------------------------------------------
LARGE_THRESHOLD = 30      # packets >= this start a new burst
OUTFILE = "burst_output.csv"
# ---------------------------------------------------------

def get_payload_len(pkt):
    if TCP in pkt and pkt[TCP].payload:
        return len(bytes(pkt[TCP].payload))
    return 0

def count_printable_ascii(payload_bytes):
    return sum(1 for b in payload_bytes if 32 <= b <= 126)

def extract_bursts(pcap_file, latency_label):
    packets = rdpcap(pcap_file)
    results = []

    burst_id = 0
    current_burst = None

    for pkt in packets:
        if TCP not in pkt:
            continue

        payload = bytes(pkt[TCP].payload)
        p_len = len(payload)
        ts = float(pkt.time)
        printable = count_printable_ascii(payload)

        if p_len == 0:
            continue

        # --- RULE: large packet => start new burst ---
        if p_len >= LARGE_THRESHOLD:
            burst_id += 1
            current_burst = burst_id
        else:
            # small packet but no burst yet → create one
            if current_burst is None:
                burst_id += 1
                current_burst = burst_id

        results.append([
            latency_label,
            current_burst,
            ts,
            p_len,
            printable
        ])

    return results


def save_csv_append(rows, outfile):
    # Create header only if NEW file
    file_exists = os.path.exists(outfile)

    with open(outfile, "a", newline="") as f:
        writer = csv.writer(f)

        if not file_exists:
            writer.writerow(["latency_label", "burst_id", "timestamp", "payload_len", "packet_string_count"])

        for row in rows:
            writer.writerow(row)

    print(f"✓ Appended {len(rows)} rows → {outfile}")


def detect_latency_from_filename(fname):
    # Detect numbers from filename e.g. "client_50.pcap" → latency = 50
    base = os.path.basename(fname)
    num = ''.join(ch for ch in base if ch.isdigit())
    return int(num) if num else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 burst_extract_append.py <pcap file> [output.csv]")
        sys.exit(1)

    pcap_file = sys.argv[1]

    if len(sys.argv) >= 3:
        OUTFILE = sys.argv[2]

    latency = detect_latency_from_filename(pcap_file)

    print(f"\n→ Processing PCAP: {pcap_file}")
    print(f"→ Latency detected: {latency} ms")
    print(f"→ Output CSV: {OUTFILE}\n")

    rows = extract_bursts(pcap_file, latency)
    save_csv_append(rows, OUTFILE)
