from __future__ import annotations

import argparse
import dataclasses
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import socket
import sys
from typing import Optional


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from helix.simulator import HelixSimulator


def generate_telemetry(path: Path, ticks: int, dt: float, seed: Optional[int]) -> None:
    sim = HelixSimulator(seed=seed)
    with path.open("w", encoding="utf-8") as fh:
        for _ in range(ticks):
            tel = sim.step(dt)
            fh.write(json.dumps(dataclasses.asdict(tel), default=str) + "\n")


def port_available(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.25)
        return sock.connect_ex(("127.0.0.1", port)) != 0


def pick_port(preferred: int) -> int:
    for port in range(preferred, preferred + 25):
        if port_available(port):
            return port
    raise RuntimeError(f"No open port found from {preferred} to {preferred + 24}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Helix telemetry and serve the visual dashboard.")
    parser.add_argument("--ticks", type=int, default=240, help="Number of simulation ticks to generate.")
    parser.add_argument("--dt", type=float, default=0.5, help="Simulated seconds per tick.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for deterministic telemetry.")
    parser.add_argument("--port", type=int, default=8765, help="Preferred local HTTP port.")
    parser.add_argument("--no-generate", action="store_true", help="Serve existing telemetry.jsonl without regenerating it.")
    args = parser.parse_args()

    os.chdir(REPO_ROOT)
    telemetry_path = REPO_ROOT / "telemetry.jsonl"
    dashboard_url_path = "/tools/telemetry_dashboard.html"

    if not args.no_generate:
        generate_telemetry(telemetry_path, args.ticks, args.dt, args.seed)
        print(f"Wrote {telemetry_path}", flush=True)
    elif not telemetry_path.exists():
        print(f"{telemetry_path} does not exist. Run without --no-generate first.", file=sys.stderr)
        return 1

    port = pick_port(args.port)
    server = ThreadingHTTPServer(("127.0.0.1", port), SimpleHTTPRequestHandler)
    url = f"http://localhost:{port}{dashboard_url_path}"
    print(f"Serving Helix telemetry dashboard at {url}", flush=True)
    print("Press Ctrl+C to stop.", flush=True)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard server stopped.", flush=True)
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
