# Linux LAN and Tailscale client access

Responses text web search uses free self-hosted SearXNG without a paid API or search key. OpenCat mixed client functions are supported, with dated public RSS search for current news. [Current compatibility, evidence and limits](OPENCAT-TOOLS-DATED-NEWS-2026-10-30.md).

OpenCat iPhone endpoint compatibility is active. [Supported native Responses scope and verification](OPENCAT-RESPONSES-ROUTING-2026-10-30.md).

The [consolidated handoff](LINUX-LLM-RUNTIME-HANDOFF.md) is the single current
reference for Linux-host access, Windows/phone clients, exact model IDs,
contexts, storage, runtime pins, backend launching and troubleshooting.
It replaces the separate Shared client, Windows-network and upgrade guides.

The authenticated gateway uses TCP **10000** and OpenAI-compatible chat,
completion and native Responses (`POST /v1/responses`) APIs. Request any enabled model from `/v1/models`
(shared API names; the internal id is in `route` and is still accepted);
the loopback model hub starts or switches its backend through the guarded launcher.
`POST /router/select {"model": ...}` preloads a model and `POST /router/unload {}` stops an idle one.
Catalog/health reads do not start a model. Existing explicit Desktop/CLI launches
remain supported.

Since December 2026 the gateway, hub, queue and web-search bridge are the shared router in
[`router/shared/`](../router/shared/README.md), identical on the NVIDIA server. AMD-specific parts
(launchers, guards, idle detection) are in `dsh/router_driver.py`; settings in `router/server.json`.
The free search service moved to `router/shared/search/start-search.py`.

The [router admission report](../hardware/ROUTER-ADMISSION-2026-10-28.md) describes
validated FIFO admission, pending count/body bounds, consistent health and preserved
HTTP/SSE errors. The user-authorized idle production restart is complete and
new router code is active; authenticated health is verified on all configured
bindings. Native capacity, access policy, worker ownership and 600-second
inference-aware idle release remain unchanged.

Credentials and live addresses stay in private local configuration.
Public documentation uses example paths and addresses. Never place an actual
API key in a handoff, source file or chat. Obtain exact IDs and coordinator state
from authenticated `/v1/models` and `/health`.

`python3 -B network/check.py` validates authentication, health, enabled IDs and
contexts, and retired-Q2 rejection without loading a model. It derives the
catalog from local configuration; `--output PATH` optionally saves a report.
`--generate` is the additional Strata Q3 SDK streaming/tool test and requires
that backend. Maya's separate normal-launcher proofs cover both selected models.

Earlier October 20 authentication/catalog checks passed for the then-thirteen profiles on
loopback/LAN/Tailscale host-self routes. Maya generation, JSON, tool round trips
and model switching passed there too; a separate remote client was not tested.
The Maya addition refreshed only the gateway; credentials and access controls
are unchanged. See the canonical handoff and [Maya report](../hardware/MAYA-2026-10-20.md).
