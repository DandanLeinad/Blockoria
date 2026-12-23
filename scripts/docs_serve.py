import asyncio
import socket

SERVERS = [
    {
        "label": "PT-BR",
        "host": "localhost",
        "port": 8000,
        "config": "zensical.toml",
        "path": "/Blockoria/pt-br/",
    },
    {
        "label": "EN",
        "host": "localhost",
        "port": 8001,
        "config": "zensical.en.toml",
        "path": "/Blockoria/en/",
    },
]


def is_port_available(host: str, port: int) -> bool:
    """Check whether a port is available."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        return sock.connect_ex((host, port)) != 0


async def run_server(server: dict) -> asyncio.subprocess.Process:
    """Start a Zensical development server."""
    label = server["label"]
    host = server["host"]
    port = server["port"]
    config = server["config"]
    path = server["path"]

    if not is_port_available(host, port):
        raise RuntimeError(f"{label}: port {port} is already in use.")

    cmd = ["zensical", "serve"]

    if config != "zensical.toml":
        cmd.extend(["-f", config])

    cmd.extend(["--dev-addr", f"{host}:{port}"])

    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )

    print(f"[INFO] {label} server started: http://{host}:{port}{path}")
    return process


async def read_output(
    process: asyncio.subprocess.Process,
    label: str,
) -> None:
    """Read server output."""
    assert process.stdout is not None

    while line := await process.stdout.readline():
        print(f"[{label}] {line.decode(errors='replace').rstrip()}")


async def main() -> None:
    processes = []

    try:
        for server in SERVERS:
            process = await run_server(server)
            processes.append((server["label"], process))

        print("\n[INFO] Both Zensical servers are running.")
        print("[INFO] Press Ctrl+C to stop both servers.\n")

        await asyncio.gather(
            *(read_output(process, label) for label, process in processes)
        )

    finally:
        print("\n[INFO] Shutting down servers...")

        for _, process in processes:
            if process.returncode is None:
                process.terminate()

        for _, process in processes:
            try:
                await asyncio.wait_for(process.wait(), timeout=5)
            except TimeoutError:
                process.kill()
                await process.wait()

        print("[INFO] All servers stopped.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[INFO] Interrupted.")
