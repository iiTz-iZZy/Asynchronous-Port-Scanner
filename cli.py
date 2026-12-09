import argparse, os, json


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

def parse_args() -> argparse.Namespace:
    """
    Configure and parse command-line arguments for the port scanner.

    Returns:
        An argparse.Namespace object containing parsed CLI options.
    """
    # Create a new ArgumentParser object. 
    parser = argparse.ArgumentParser(description="Asynchronous TCP Port Scanner with Banner Grabbing") # "description=" argument gives a brief description of what the program does and how it works.

    # The ArgumentParser.add_argument() method attaches individual argument specifications to the parser. It supports positional arguments, options that accept values, and on/off flags.
    parser.add_argument("host", help="Target IPv4 address or domain name (e.g., 127.0.0.1 or scanme.nmap.org)")
    parser.add_argument("-p", "--ports", default="1-1024", help="Ports to scan: single, comma-separated or range (default: 1-1024)")
    parser.add_argument("-t", "--timeout", type=float, default=1.0, help="Connection timeout per port in seconds (default: 1.0)")
    parser.add_argument("-c", "--concurrency", type=int, default=500, help="Maximum number of concurrent connections (default: 500)")
    parser.add_argument("-o", "--output", help="File path to save the scan results (.json or .txt format)")

    # The ArgumentParser.parse_args() method runs the parser and places the extracted data in a argparse.Namespace object.
    return parser.parse_args()

def save_report(data: dict, filepath: str) -> None:
    """
    Serialize scan results to a formatted JSON or plain text file based on extension.

    Args:
        data: Dictionary containing metadata and open port results.
        filepath: Destination file path (.json or .txt).

    Raises:
        ValueError: If the file extension is not supported.
    """

    # Extract the file extension and normalize it to lowercase
    _, ext = os.path.splitext(filepath)
    ext = ext.lower()

    if ext == ".json":
        # Write structured data as a formated JSON file
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    elif ext == ".txt":
        # Format and write scan results as human-readable plain text
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"Host: {data['host']}\nIP: {data['ip']}\n")
            f.write(f"Scan duration: {data['scan_duration_sec']}s\n")
            f.write(f"Open ports:\n")

            # Iterate over discovered ports and append banners if available
            for item in data["open_ports"]:
                banner = f" | Banner: {item['banner']}" if item.get("banner") else ""
                f.write(f" - Port {item['port']}/tcp OPEN{banner}\n")

    else:
        # Reject unsupported file extansions
        raise ValueError(f"Unsupported file format: '{ext}'. Use .json or .txt")

