# /// script
# requires-python = ">=3.11"
# dependencies = ["zensical"]
# ///
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Serve the pt-BR and English documentation at the same time."""

import asyncio
import shutil
import socket
import subprocess
import sys
from pathlib import Path

# The script lives in scripts/, so the repository root is one level up.
ROOT = Path(__file__).resolve().parent.parent
HOST = "localhost"

SERVERS = [
    {
        "label": "PT-BR",
        "lang": "pt-BR",
        "port": 8000,
        "config": "zensical.toml",
        "path": "/Blockoria/pt-br/",
    },
    {
        "label": "EN",
        "lang": "en",
        "port": 8001,
        "config": "zensical.en.toml",
        "path": "/Blockoria/en/",
    },
]


def copy_assets() -> None:
    """Copy the shared assets into each language folder."""
    for server in SERVERS:
        shutil.copytree(
            ROOT / "docs" / "assets",
            ROOT / "docs" / server["lang"] / "assets",
            dirs_exist_ok=True,
        )


def is_port_available(port: int) -> bool:
    """Check whether a port is available."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        return sock.connect_ex((HOST, port)) != 0


def find_port_owners(port: int) -> list[tuple[int, str]]:
    """Return (PID, process name) for what listens on a port (Windows only)."""
    if sys.platform != "win32":
        return []

    command = (
        f"Get-NetTCPConnection -LocalPort {port} -State Listen "
        "-ErrorAction SilentlyContinue | "
        "Select-Object -ExpandProperty OwningProcess -Unique | "
        'ForEach-Object { "$_;$((Get-Process -Id $_).ProcessName)" }'
    )
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        errors="replace",
        check=False,
    )

    owners = []
    for line in result.stdout.splitlines():
        pid, _, name = line.strip().partition(";")
        if pid.isdigit():
            owners.append((int(pid), name or "unknown"))
    return owners


def check_ports() -> None:
    """Report every busy port, then exit before starting any server."""
    busy = [s for s in SERVERS if not is_port_available(s["port"])]
    if not busy:
        return

    for server in busy:
        port = server["port"]
        print(f"[ERROR] {server['label']}: port {port} is already in use.")

        owners = find_port_owners(port)
        if not owners:
            print("        Could not identify the process.")

        for pid, name in owners:
            print(f"        Process: {name} (PID {pid})")
            print(f"        To stop it: Stop-Process -Id {pid}")

    sys.exit(1)


async def run_server(server: dict) -> asyncio.subprocess.Process:
    """Start a Zensical development server."""
    port = server["port"]

    process = await asyncio.create_subprocess_exec(
        "zensical",
        "serve",
        "-f",
        server["config"],
        "--dev-addr",
        f"{HOST}:{port}",
        cwd=ROOT,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )

    print(f"[INFO] {server['label']}: http://{HOST}:{port}{server['path']}")
    return process


async def read_output(process: asyncio.subprocess.Process, label: str) -> None:
    """Print the server output with its language label."""
    assert process.stdout is not None

    while line := await process.stdout.readline():
        print(f"[{label}] {line.decode(errors='replace').rstrip()}")


async def main() -> None:
    processes: list[tuple[str, asyncio.subprocess.Process]] = []

    try:
        copy_assets()

        for server in SERVERS:
            processes.append((server["label"], await run_server(server)))

        print("\n[INFO] Press Ctrl+C to stop both servers.\n")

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
    check_ports()

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[INFO] Interrupted.")
