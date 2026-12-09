import asyncio
HTTP_PORTS = {80, 8080} # default HTTP ports

def clean_http_banner(raw_banner: str) -> str:
    """
    Remove unnecessary headers from the HTTP banner.

    Args:
        raw_banner: banner from grab_banner() function, that needs to be cleared of unnecessary headings.

    Returns:
        A clean string containing the banner, or same string will return if it is not HTTP banner.
    """
    # Check if this is real http banner
    if not raw_banner.startswith("HTTP/"):
        return raw_banner.strip()

    # Strip the body if the server ignored HEAD and split headers into lines
    lines = raw_banner.split("\r\n\r\n", 1)[0].split("\r\n")
    status_line = lines[0].strip()

    # Parse headers into a case-insensitive dictionary
    headers = {}
    for line in lines[1:]:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()

    result = [status_line]
    if "server" in headers:
        result.append(f"Server: {headers['server']}")
    if "x-powered-by" in headers:
        result.append(f"Powered-By: {headers['x-powered-by']}")

    return " | ".join(result)

async def grab_banner(reader: asyncio.StreamReader, writer: asyncio.StreamWriter, host: str, port: int, timeout: float = 2.0) -> str:
    """
    Attempt to read the service banner from an open connection.

    Args:
        reader: The asyncio StreamReader associated with the open socket.
        timeout: Maximum time in seconds to wait for banner data.

    Returns:
        A decoded, stripped, clean string containing the banner, or an empty string if none is received.
    """
    # Some services (like HTTP) wait for a client request before sending data, causing a timeout
    if port in HTTP_PORTS:
        # The HEAD method asks for a response identical to a GET request, but without a response body.
        request = f"HEAD / HTTP/1.1\r\nHost: {host}\r\nUser-Agent: curl/8.5.0\r\nConnection: close\r\n\r\n" # Minimal http request
        try:
            writer.write(request.encode())  # The function write() put our http request into the local buffer. Return None.
            await writer.drain()            # At this line script waits until OS send our request into network and clear buffer. Return None.

        except (asyncio.TimeoutError, OSError):
            return ""

    try:
        # Read up to 1024 bytes from the stream within the specified timeout 
        raw_banner = await asyncio.wait_for(reader.read(1024), timeout=timeout)

        # Decode bytes to UTF-8, ignoring invalid byte sequences, and remove trailing whitespace
        raw_banner = raw_banner.decode("utf-8", errors="ignore").strip()
        
        return clean_http_banner(raw_banner)

    except (asyncio.TimeoutError, OSError):
        return ""


async def scan_port(host: str, port: int, semaphore: asyncio.Semaphore, timeout: float = 1.0) -> dict | None:
    """
    Check if a single TCP port is open on the target host and grab its banner.

    Args:
        host: Target IP address or domain name.
        port: TCP port number to check (1-65535).
        semaphore: Asyncio semaphore to limit the number of concurrent connections.
        timeout: Connection timeout in seconds.

    Returns:
        A dictionary with port details if open, or None if closed/filtered.
    """
    # Acquire semaphore slot to avoid exhausting OS file descriptors (ulimit)
    async with semaphore:
        try:
            # Initiate non-blocking TCP connection
            conn = asyncio.open_connection(host, port)
            reader, writer = await asyncio.wait_for(conn, timeout=timeout)

            # Port is open; attempt to retrieve the service banner
            banner = await grab_banner(reader, writer, host, port)

            # Gracefully close the connection to free up system resources
            writer.close()
            await writer.wait_closed()

            return {"port": port, "status": "open", "banner": banner}
        except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
            # TimeoutError -> Port is likely filtered by a firewall
            # ConnectionRefusedError -> Port is closed (RST packet received)
            # OSError -> Network unreachable or host resolution failure
            return None
