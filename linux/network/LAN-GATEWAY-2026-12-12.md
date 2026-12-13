# LAN gateway check, December 12, 2026

The private listener still pointed to a previous DHCP lease. Only loopback and Tailscale were bound. Updated the LAN listener and interface to match the Wi-Fi default route and restarted the idle API gateway. The hub stayed up. The bearer key, allowed subnets, firewall and model settings were unchanged.

The server now listens on TCP 10000 on all three configured addresses. Authenticated requests from the server returned HTTP 200 for both `/health` and `/v1/models` on each address, with nine routes. No model was loaded.

After the two Radiance additions, authenticated server checks passed again on all three addresses with eleven routes. The Mac reached the Wi-Fi listener directly with proxies disabled and received the expected HTTP 401 without credentials. This verifies LAN reachability. Authenticated Mac inference was outside this check. A DHCP reservation would prevent another lease mismatch.
