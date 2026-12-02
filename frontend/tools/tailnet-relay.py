"""Pass connections from other addresses of this machine to the demo's dev server on 127.0.0.1, byte for byte (websockets too).

    python tools/tailnet-relay.py <port> <address> [<address> ...]

tools/demo-remote.mjs starts it, so the Tailscale address is served by Python, which Windows Firewall lets through on Private
networks (Tailscale is one), where it blocks Node.js on this machine. Standard library only.
"""

import asyncio
import sys

EVERYWHERE = {"0.0.0.0", "::", "*", ""}


async def pipe(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except (ConnectionError, OSError):
        pass
    finally:
        writer.close()


async def main(port: int, hosts: list[str]) -> None:
    async def relay(client_reader: asyncio.StreamReader, client_writer: asyncio.StreamWriter) -> None:
        try:
            local_reader, local_writer = await asyncio.open_connection("127.0.0.1", port)
        except OSError:
            client_writer.close()
            return
        await asyncio.gather(pipe(client_reader, local_writer), pipe(local_reader, client_writer))

    servers = [await asyncio.start_server(relay, host, port) for host in hosts]
    print(f"Relaying {', '.join(hosts)} port {port} to 127.0.0.1:{port}", flush=True)
    await asyncio.gather(*(s.serve_forever() for s in servers))


if __name__ == "__main__":
    port, hosts = int(sys.argv[1]), sys.argv[2:]
    if not hosts or EVERYWHERE & set(hosts):
        sys.exit("Name the addresses to relay, never every address (0.0.0.0).")
    try:
        asyncio.run(main(port, hosts))
    except KeyboardInterrupt:
        pass
    except OSError as problem:
        sys.exit(f"Could not listen on {', '.join(hosts)} port {port}: {problem}. Is the Bombadil server already running?")
