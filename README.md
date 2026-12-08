# Asynchronous TCP Port Scanner

A lightweight, high-performance command-line TCP port scanner built with Python 3.11+ using **strictly standard built-in libraries** (`asyncio`, `socket`, `argparse`, `json`, `time`) with zero external dependencies.

Developed as a term project for a *Computer Network* class to demonstrate non-blocking socket I/O, transport-layer conectivity, and OS-level resource management.

## Key Features

- **Asynchronous Scanning Engine:** Uses `asyncio.open_connection()` and non-blocking sockets to scan thousands of ports concurrently without thread overhead.
- **Concurrency & Resource Control:** Implements `asyncio.Semaphore` to cap simultaneous open sockets, preventing OS file descriptor exhaustion (`Too many open files` / `EMFILE`).
- **Upfront DNS Resolution:** Resolves target hostnames once prior to scanning to eliminate redundant DNS queries per port.
- **Service Banner Grabbing:** Captures initial application-layer banners (e.g., SSH, FTP, SMTP) from open ports using bounded read timeouts.
- **Flexible Port Parsing:** Supports single ports, comma-separated lists and port ranges (e.g., `22,80,8000-8100`).
- **Structured JSON or Plain Text Export:** Saves scan metadata, duration and discovered open ports with banners to a formatted JSON or plain text file.

## Project Structure

```text
├── main.py      # Entry points, DNS resolution, scan orchestration and console output
├── scanner.py   # Asynchronous TCP connect logic, semaphore control and banner grabbing
├── cli.py       # Command-line argument parsing (argparse) and JSON report serialization
└── README.md    # Project documentation
```

## Requirements

- **Python:** 3.11 or higher
- **Dependencies:** None (uses Python Standard Library only)
- **OS:** Linux (Ubuntu / WSL) or Windows 10/11

## Usage

Run a basic scan against a target host (scans ports `1-1024` by default):
```bash
python3 main.py scanme.nmap.org
```

Scan specific ports and ranges with custom concurrency and timeout, saving results to JSON or plain text file:
```bash
python3 main.py scanme.nmap.org -p 22,80,443,8000-9000 -c 500 -t 1.0 -o results.json
```

## CLI Arguments

| Argument | Short | Default | Description |
| :--- | :--- | :--- | :--- | 
| `host` | `None` | *(Required)* | Target IPv4 address or domain name |
| `--ports` | `-p` | `1-1024` | Ports to scan (single, comma-separated or range (-) |
| `--timeout` | `-t` | `1.0` | Connection timeout per port in seconds |
| `--concurrency` | `-c` | `500` | Maximum number of concurrent connections (`Semaphore` limit) |
| `--output` | `-o` | `None` | File path to export scan result in JSON or plain text format |

## Example Output

```text
[*] Starting scan on scanme.nmap.org (45.33.32.156) for 1024 ports...
[+] Scan completed in 1.42s. Open ports found: 2
    - Port 22/tcp OPEN | Banner: SSH-2.0-OpenSSH_6.6.1p1 Ubuntu-2ubuntu2.13
    - Port 80/tcp OPEN
[*] Report saved to results.json
```

## ⚡ Performance Benchmark

Tested with timeout `-t 1.0`:

| Target | Port Range | Concurrency (`-c`) | Execution Time | Speed (approx.) |
| :--- | :--- | :--- | :--- | :--- |
| `127.0.0.1` | `1-1000` (1,000 ports) | `500` | `0.19s` | ~5,263 ports/s |
| `127.0.0.1` | `1-10000` (10,000 ports) | `500` | `3.28s` | ~3,049 ports/s |
| `127.0.0.1` | `1-10000` (10,000 ports) | `1000` | `3.54s` | ~2,825 ports/s |
| `scanme.nmap.org` | `1-1000` (1,000 ports) | `500` | `1.44s` | ~694 ports/s |

**Test Environment:**
- **OS:** Ubuntu 24.04.5 LTS (WSL2 on Windows 10)
- **CPU:** AMD Ryzen 7 7730U with Radeon Graphics
- **Python:** 3.12.3

## Disclaimer

This tool is developed strictly for educational purposes and authorized network diagnostics. Do not scan networks or hosts without explicit permission from the owner.

