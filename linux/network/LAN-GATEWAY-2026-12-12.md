# LAN gateway check, December 12, 2026

The private listener still pointed to a previous DHCP lease. Only loopback and Tailscale were bound. Updated the LAN listener and interface to match the Wi-Fi default route and restarted the idle API gateway. The hub stayed up. The bearer key, allowed subnets, firewall and model settings were unchanged.

The server now listens on TCP 10000 on all three configured addresses. Authenticated requests from the server returned HTTP 200 for both `/health` and `/v1/models` on each address, with nine routes. No model was loaded.

The Mac received HTTP 401 as expected without credentials over Tailscale. Its direct Wi-Fi request failed with “No route to host” before HTTP. Verify client network access separately. A future DHCP address change will require updating the listener again unless the router reserves the lease.
