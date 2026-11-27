import asyncio
import socket 

async def scan_port(host: str, port: int, timeout: float = 1.0) -> dict | None:
    # Checks the port and tries to receive the banner
    try:
        conn = asyncio.open_connection(host, port)
        reader, writer = await asyncio.wait_for(conn,timeout=timeout)

        banner = ""

        try:
            data = await asyncio.wait_for(reader.read(1024), timeout=0.5)
            banner = data.decode(errors="ignore").strip()
        except asyncio.TimeoutError:
            pass

        writer.close()
        await writer.wait_closed()
        return {"port": port, "status": "open", "banner": banner}
    except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
        return None


