# TCP Session Hijacking — Latency Study (Research Repository)

This repository contains code, data, and plotting utilities used for a small experimental study on TCP session hijacking success and how client/server latency affects attacker success rate. The materials were used as a research reference and include scripts to run an active injection experiment (auto-hijack), tools to extract burst characteristics from PCAPs, and plotting code to reproduce the figures.

Reference (attached):

- TCP_Session_Hijacking_Latency_Study.pdf.pdf — experiment write-up and results used as the research reference for this code.

IMPORTANT: This code performs active network packet injection and should only be used in controlled, isolated lab environments for research/education. Do not use these tools against networks, services, or systems without explicit authorization.

## Repository layout

- `docker-compose.yml` — compose file used to build/run experiment containers (attacker, client, server).
- `image_ubuntu_mitnick/` — Dockerfile and image build context used for the experiment environment.
- `volumes/` — primary working folder mounted into containers containing scripts, PCAPs, CSV results and plotting code.
  - `autohijack.py` — continuous attacker script that listens for client→server packets and attempts TCP payload injection using Scapy.
  - `burst_analyzer_client.py`, `burst_analyzer_server.py`, `burst_analyzer_client-server.py` — PCAP processing scripts that extract burst statistics and save CSVs.
  - `plot_code/` — plotting scripts (Matplotlib / pandas / numpy) that generate figures from CSV outputs.
  - `pcap/` — recorded PCAPs used in analysis (organized by client, server, client-server).
  - `csv/` — CSV results and intermediate outputs (e.g., `auto_results_client.csv`, `server_bursts.csv`).

## High-level description

The experiment workflow in the repository is roughly:

1. Start three containers (attacker, client, server) via `docker-compose` or run the code on an isolated test network.
2. The client and server exchange TCP traffic while the attacker runs `autohijack.py` to inject packets timed to win a TCP race.
3. Packets are captured as PCAPs. The `burst_analyzer_*` scripts parse PCAPs to extract bursts and produce CSV datasets.
4. The `plot_code/` scripts read the CSVs and generate the figures used in the study.

## Dependencies

The analysis and attacker scripts require the following (minimum) Python packages:

- Python 3.8+
- scapy
- pandas
- matplotlib
- numpy

Suggested install (prefer a virtualenv):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install scapy pandas matplotlib numpy
```

Note: The attacker script (`autohijack.py`) must be run with privileges that permit raw packet send/recv (CAP_NET_RAW) and on an appropriate network interface. When using the provided Docker image the containers are run privileged.

## Quickstart — using Docker (recommended for reproducibility)

1. Build and start the experiment containers (from repo root):

```bash
docker-compose build
docker-compose up -d
```

2. Enter the attacker container (name shown in `docker-compose.yml` is `seed-attacker`):

```bash
docker exec -it seed-attacker bash
cd /volumes
python3 autohijack.py
```

3. Create traffic between the client and server containers (the repo includes helper scripts under `volumes/sh/`) and capture PCAPs. The experiment environment in `docker-compose.yml` uses network `10.9.0.0/24` by default in this setup.

## Running analysis locally (without Docker)

1. Ensure you have Python 3 and the packages listed above installed.
2. Convert or copy PCAP files into `volumes/pcap/` (or point the analyzer to any PCAP path).
3. Example: extract bursts from a single client PCAP and append results to a CSV:

```bash
python3 volumes/burst_analyzer_client.py volumes/pcap/client/client_50.pcap volumes/csv/client_bursts.csv
```

4. Example: run the client–server combined burst extractor and save results:

```bash
python3 volumes/burst_analyzer_client-server.py volumes/pcap/client-server/client-server_100-100.pcap volumes/csv/client-server_bursts.csv "100"
```

5. Generate plots (from CSVs):

```bash
python3 volumes/plot_code/plot_client.py
python3 volumes/plot_code/plot_server_burst.py volumes/csv/server_bursts.csv
```

Output files (PNGs/CSVs) will be created in the current directory or paths defined in the scripts.

## Reproducing the paper figures

Follow the Quickstart steps to run experiments and collect PCAPs. Then run the burst analyzers to produce CSVs and finally run the plotting scripts in `volumes/plot_code/`. The plotting scripts are written to read the CSVs produced by the analyzers and will export PNGs with the figures.

## Data and results

- Raw PCAPs are kept under `volumes/pcap/`.
- Aggregated CSV outputs are in `volumes/csv/`.
- Generated images are placed by the plotting scripts (see `volumes/plot_code/` for exact filenames).

## Citation / Acknowledgements

If you use these materials in academic work, please cite the accompanying report and mention this repository as the experiment artifact. The attached PDF (`TCP_Session_Hijacking_Latency_Study.pdf.pdf`) contains the write-up and figures used as the research reference.

## Ethical notice

This repository contains offensive/defensive networking code and should be used responsibly. Only run experiments in isolated lab networks where you have permission. The authors and maintainers are not responsible for misuse.

## Contact

If you want help reproducing the experiments or packaging this repo for distribution, open an issue or contact the project owner.

