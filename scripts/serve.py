#!/usr/bin/env python3
"""Start both zensical servers (PT-BR and EN) for local development."""

import argparse
import asyncio
import signal
import sys
from pathlib import Path


async def run_server(config: str, port: int, label: str) -> asyncio.subprocess.Process:
    """Start a zensical serve subprocess."""
    cmd = [
        "uvx",
        "zensical@latest",
        "serve",
        "-f",
        config,
        "--dev-addr",
        f"localhost:{port}",
    ]

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    print(f"[INFO] Started {label} server on http://localhost:{port}/Blockoria/")
    return proc


async def read_stream(stream: asyncio.StreamReader, label: str):
    """Read and print subprocess output with label prefix."""
    while True:
        line = await stream.readline()
        if not line:
            break
        print(f"[{label}] {line.decode().rstrip()}")


async def main():
    parser = argparse.ArgumentParser(description="Start zensical servers for PT-BR and EN")
    parser.add_argument(
        "--port-pt", type=int, default=8000, help="PT-BR server port (default: 8000)"
    )
    parser.add_argument(
        "--port-en", type=int, default=8001, help="EN server port (default: 8001)"
    )
    parser.add_argument(
        "--config-pt",
        default="zensical.toml",
        help="PT-BR config file (default: zensical.toml)",
    )
    parser.add_argument(
        "--config-en",
        default="zensical.en.toml",
        help="EN config file (default: zensical.en.toml)",
    )
    args = parser.parse_args()

    # Verify config files exist
    for config in [args.config_pt, args.config_en]:
        if not Path(config).exists():
            print(f"[ERROR] Config file not found: {config}", file=sys.stderr)
            sys.exit(1)

    # Check uvx availability
    import shutil

    if not shutil.which("uvx"):
        print(
            "[ERROR] uvx not found. Install uv: https://docs.astral.sh/uv/getting-started/installation/",
            file=sys.stderr,
        )
        sys.exit(1)

    print(f"Starting PT-BR server on http://localhost:{args.port_pt}/Blockoria/")
    print(f"Starting EN server on http://localhost:{args.port_en}/Blockoria/en/")
    print("Press Ctrl+C to stop both servers\n")

    # Start both servers
    pt_proc = await run_server(args.config_pt, args.port_pt, "PT-BR")
    en_proc = await run_server(args.config_en, args.port_en, "EN")

    # Read output from both
    tasks = [
        asyncio.create_task(read_stream(pt_proc.stdout, "PT-BR")),
        asyncio.create_task(read_stream(pt_proc.stderr, "PT-BR-ERR")),
        asyncio.create_task(read_stream(en_proc.stdout, "EN")),
        asyncio.create_task(read_stream(en_proc.stderr, "EN-ERR")),
    ]

    # Wait for Ctrl+C (KeyboardInterrupt)
    print("\nPress Ctrl+C to stop both servers...")
    try:
        await asyncio.gather(*tasks)
    except KeyboardInterrupt:
        print("\nShutting down...")

    # Cleanup
    for proc in (pt_proc, en_proc):
        if proc.returncode is None:
            proc.terminate()
            try:
                await asyncio.wait_for(proc.wait(), timeout=5.0)
            except asyncio.TimeoutError:
                proc.kill()
                await proc.wait()

    print("Servers stopped.")


async def read_stream(stream: asyncio.StreamReader, label: str):
    """Read and prefix stream output with label."""
    while True:
        line = await stream.readline()
        if not line:
            break
        print(f"[{label}] {line.decode().rstrip()}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(0)
