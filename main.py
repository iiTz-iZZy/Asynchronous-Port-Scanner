import asyncio, socket, time
from cli import parse_args, parse_ports, save_report
from scanner import scan_port

async def run_scan(host: str, ports: list[int], timeout: float, concurrency: int) -> list[dict]:
    """
    Orchestrate concurrent scanning across a list of target ports.

    Args:
        host: Resolved target IP address or hostname.
        ports: List of TCP ports to scan.
        timeout: Connection timeout in seconds.
        concurrency: Max concurrent coroutines allowed.

    Returns:
        A list of dictionaries representing open ports.
    """
    # Semaphore prevents opening too many sockets simultaneously
    semaphore = asyncio.Semaphore(concurrency)

    # Create coroutine tasks for all target ports
    tasks = [scan_port(host, port, semaphore, timeout) for port in ports]

    # Execute all tasks concurrently and wait for completion
    results = await asyncio.gather(*tasks)

    # Filter out None values (closed/filtered ports)
    return [res for res in results if res is not None]

async def main() -> None:
    """Main entry point for the CLI port scanner."""
    args = parse_args()

    # Resolve domain name to IP address upfront to avoid repeated DNS lookups per port
    try:
        # Translate a host name to IPv4 address format. The IPv4 address is returned as a string, such as '100.50.200.5'. If the host name is an IPv4 address itself it is returned unchanged.
        target_ip = socket.gethostbyname(args.host)
    # A subclass of OSError, this exception is raised for address-related errors.
    except socket.gaierror:
        print(f"[!] Error: Could not resolve hostname '{args.host}'")
        return

    try:
        ports = parse_ports(args.ports)
    except ValueError:
        print(f"[!] Error: Invalid port format '{args.ports}'")
        return

    print(f"[*] Starting scan on {args.host} ({target_ip}) for {len(ports)} ports...")
    start_time = time.perf_counter()

    # Run the asynchronous port scan
    open_ports = await run_scan(target_ip, ports, args.timeout, args.concurrency)

    elapsed = time.perf_counter() - start_time
    print(f"[+] Scan completed in {elapsed:.2f}s. Open ports found: {len(open_ports)}")

    # Display open ports in the terminal
    for item in open_ports:
        banner_info = f" | Banner: {item['banner']}" if item["banner"] else ""
        print(f"    - Port {item['port']}/tcp OPEN{banner_info}")

    # Save structured report to .json or .txt if --output flag was provided
    if args.output:
        report = {"host": args.host, "ip": target_ip, "scan_duration_sec": round(elapsed, 2), "open_ports": open_ports}
        try:
            save_report(report, args.output)
            print(f"[*] Report saved to {args.output}")
        except ValueError as e:
            print(f"[!] Error: {e}")

if __name__ == "__main__":
    try:
        # Start the asyncio event loop
        asyncio.run(main())
    except KeyboardInterrupt:
        # Handle Ctrl+C gracefully without printing a noisy Python traceback
        print("\n[!] Scan interrupted by user.")





