#!/usr/bin/env python3
"""AMD entry point for the shared authenticated API gateway (router/shared/shared_gateway.py).

Port 10000 on loopback, LAN and Tailscale. Requests go to the loopback model hub on
127.0.0.1:30100, which starts or switches backends on demand. Settings: router/server.json
and the private dsh/data/network-access.json.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'router/shared'))
sys.path.insert(0, str(ROOT / 'dsh'))
import shared_config as router_config  # noqa: E402
import model_catalog  # noqa: E402
import shared_gateway  # noqa: E402

CONFIG = router_config.load(ROOT)


def catalog():
    """Enabled internal routes (kept for local checks such as hardware/test_upgrade.py)."""
    return model_catalog.catalog(ROOT)


def public_catalog():
    return model_catalog.public_catalog(ROOT)


def main():
    shared_gateway.main(CONFIG)


if __name__ == '__main__':
    main()
