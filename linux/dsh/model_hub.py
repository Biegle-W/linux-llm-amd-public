#!/usr/bin/env python3
"""AMD entry point for the shared loopback model hub (router/shared/shared_hub.py) on 127.0.0.1:30100.

A request naming any enabled model (shared API name or internal route id) is proxied to its
backend. If that backend is not serving, the guarded launcher (dsh/start-backend-terminal)
starts it headlessly; its startup handover stops the previous backend and keeps every
memory/VRAM guard. Switches wait for in-flight replies, never run while hardware/generated/GPU-LOCK
is held, and are serialized. Streaming clients receive SSE keep-alives while a model loads.
POST /router/select preloads a model; POST /router/unload stops an idle backend.
After ten minutes of inference inactivity the idle watcher stops only managed inference.
Local clients may call this hub without a key; it listens on loopback only.
"""
import argparse
from pathlib import Path
import sys

DSH = Path(__file__).resolve().parent
sys.path.insert(0, str(DSH.parent / 'router/shared'))
sys.path.insert(0, str(DSH))
import shared_config as router_config  # noqa: E402
import shared_hub  # noqa: E402
from router_driver import Driver  # noqa: E402

CONFIG = router_config.load(DSH.parent)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=CONFIG['hub_port'])
    args = parser.parse_args()
    shared_hub.serve(Driver(), CONFIG, port=args.port)


if __name__ == '__main__':
    main()
