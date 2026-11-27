import argparse
import json

def parse_ports(port_str: str) -> list[int]:
    """
    Parse a port specification string into a sorted list of unique port numbers.

    Supports single ports, comma-separated values, and ranges (e.g., "22,80,8000-8100").

    Args:
        port_str: Raw string provided via CLI arguments.

    Returns:
        A sorted list of valid integer ports.
    """
    ports: set[int] = set()
    for part in port_str.split(","):
        part = part.strip()
        if "-" in part:
            start_str, end_str = part.split("-", 1)
            start, end = int(start_str), int(end_str)
            # Add all ports within the inclusive range
            ports.update(range(start, end + 1))
        else:
            ports.add(int(part))

    # Filter out invalid port numbers outside the standard TCP range (1-65535)
    return sorted(p for p in ports if 1 <= p <= 65535)

def parse args() -> argparse.Namespace:
    """
    Configure and parse command-line arguments for the port scanner.

    Returns:
        An argparse.Namespace object containing parsed CLI options.
    """
    parser = argparse.ArgumentParser(description="Asynchronous TCP Port Scanner with Banner Grabbing")
    parser.add_argument("host", help="Target IPv4 address or domain name (e.g., 127.0.0.1 or scanme.nmap.org)")
    parser.add_argument("-p", "--ports", default="1-1024", help="Ports to scan: single, comma-separated or range (default: 1-1024)")
    parser.add_argument("-t", "--timeout", type=float, default=1.0, help="Connection timeout per port in seconds (default: 1.0)")
    parser.add_argument("-c", "--concurrency", type=int, default=500, help="Maximum number of concurrent connections (default: 500)")
    parser.add_argument("-o", "--output", help="File path to save the scan results in JSON format")
    return parser.parse_args()

def save_report(data: dict, filepath: str) -> None:
    """
    Serialize scan results to a formatted JSON file.

    Args:
        data: Dictionary containing metadata and open port results.
        filepath: Destination file path.
    """
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

