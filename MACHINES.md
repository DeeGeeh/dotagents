# Machines

All machines are on my Tailscale tailnet. Use hostnames, not raw IPs.

* `diar-work`: laptop, daily driver. Pop!_OS 24.04 with COSMIC, user `diar`.
* `diar-home`: always-on home box. `ssh diar-home` (user `dee`). Anything that must stay up runs here.
* `diar-boat`: remote T3 box, run by the t3boat app. It idles and wakes on its own, so leave its uptime alone. Manage it through t3boat.

## Remote localhost

Open a remote dev server through the SSH tunnels, not a Chrome proxy (proxy policies broke localhost before):

```sh
systemctl --user start diar-home-tunnel diar-boat-tunnel
```

Home's port 3000 shows up at `127.0.0.1:13000`, boat's at `127.0.0.1:23000`.

## Known fixes

* Laptop sleeps while plugged in: auto-suspend is Never on AC and 15 min on battery. Keep both. The last time it happened, UPower showed the charger had stopped delivering power, so check `upower` history and the cable or dock before blaming COSMIC.
* Tailscale SSH says "policy does not permit SSH as diar": the user on diar-home is `dee`. Use `ssh diar-home`.
