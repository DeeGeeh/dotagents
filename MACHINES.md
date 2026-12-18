# Machines

All on my Tailscale tailnet. Use hostnames, not raw IPs.

* `diar-work`: laptop, daily driver. Pop!_OS 24.04 with COSMIC, user `diar`. Runs the T3 desktop app and t3boat.
* `diar-home`: always-on home box. `ssh diar-home` (user `dee`). Anything that must stay up runs here.
* Boats are disposable: create one through t3boat for a task and delete it after. There is no persistent boat.
* New boats start from the default Boat environment `base`, which clones dotagents to `~/dotagents` and runs its `boat-setup.sh` (blocking) on every start: links `~/.agents`, CLAUDE.md and skills, installs `hog`. Boat's CLI can't set setup scripts; use Dashboard > Environment or `PUT /api/v1/environments/<id>` with the full repo list.
* `diar-home` runs OpenSEO (Docker Compose in `~/projects/open-seo`, `COMPOSE_FILE=deploy/standalone/compose.yaml`) at https://diar-home.tail9e83ae.ts.net:8453 via `tailscale serve`, tailnet only. MCP at `/mcp`.

Home's port 3000 is at `127.0.0.1:13000` via `systemctl --user start diar-home-tunnel`.

## Known fixes

* aos-v2 on diar-work: Docker Engine + Compose from Docker's apt repo (noble), `diar` in the `docker` group. `npm run db:up` in `~/legit/repos/aos-v2` runs Postgres 16 on 5433; `.env.local` there holds the PG vars. In a worktree, export `PGHOST=127.0.0.1 PGPORT=5433 PGUSER=aos PGPASSWORD=aos` for the db, access and browser tests.
* Docker on diar-work starts on demand: `docker.service` and `containerd.service` are disabled, `docker.socket` starts them on first use. aos-v2 Postgres is `unless-stopped`, so it stays down until `npm run db:up`.
* Agent shells on diar-work may not have the `docker` group applied even though `diar` is in it (`permission denied` on docker.sock). Run docker through `sg docker -c "..."`, e.g. `sg docker -c "docker compose up -d --wait"` for debt-squared Postgres on 5434.
* Firebase MCP on diar-work uses the global `firebase-tools` (`npm i -g firebase-tools` to update) via `firebase mcp`: user-scope server in `~/.claude.json` and `~/.claude-work/.claude.json`, `[mcp_servers.firebase]` in Codex. The `firebase@claude-plugins-official` plugin (per-session npx) is disabled in both. `tools/list` takes ~27s, so `claude mcp list` reports a timeout even though sessions connect.
* DisplayLink (Synaptics apt repo, evdi) was purged from diar-work on 2026-12-10.
* aos-v2 CI tools on diar-work, in `~/.local/bin`: gitleaks 8.30.1 and semgrep 1.188.0 (`uv tool install semgrep==X`) match the versions pinned in `checks.yml`, so bump them together; actionlint is the latest release.

* diar-home git over SSH fails with "Permission denied (publickey)": the key lives in the desktop keyring agent, so the desktop session must be logged in.
* t3boat shows a machine as "Deleted on Boat": `boat list --all`, `boat resume <id>` if only stopped, then restart t3boat.
* T3 on a boat crash-loops with "database disk image is malformed": stop `t3code.service`, back up `~/.t3/userdata/statev2.sqlite*`, rebuild with `sqlite3 statev2.sqlite .dump` (change the final ROLLBACK to COMMIT) into a new file, swap it in, restart the service.
* Origo pre-push fails on a boat with `bun check` "Script not found": the box has Bun 1.3.14, the repo pins 1.4.3 (`.bun-version`). Put a 1.4.3 binary on `PATH` for the push.
* Boat machine in `state: error` with "timeout waiting for lazyfs mount": the VM boots on the bare base image (no `~/.t3`) while lazyfs replays the snapshot chain one generation at a time (`sudo tail /var/lib/ascii-lazy/daemon.out`, `fold.commit.genN`). A long chain takes hours, so `boat recover` returns 409 and only Boat can compact the chain. Report it with `boat feedback`, then delete it and make a fresh boat.
* Boat sleeps a machine mid-run even with an SSH session open: set t3boat `keep_awake` for long benchmarks or builds.
* Sherpa: the web app is on Vercel (`legit-ai/legit-sherpa`, https://legit-sherpa.vercel.app), the agents on diar-home (`sherpa.service`, user unit, starts at boot, port 4700 localhost only), the database on Supabase (`sherpa`, Stockholm). The old local Postgres on diar-home (port 5435) is unused since 2026-12-17 and kept as a backup. Keep `vercel` there at 62.2.0 (`npm i -g vercel@62.2.0`): 69.x changed the `vercel logs --json` format and Sherpa can't read it.

## Claude accounts

* Company Claude seat: T3 provider instance `claudeWork` ("Claude Work") with config dir `~/.claude-work` on every machine. `CLAUDE.md`, `settings.json`, `skills`, `agents` and `plugins` there are symlinks into `~/.claude`. Log in with `CLAUDE_CONFIG_DIR=~/.claude-work claude auth login`. The personal account stays on the default `claudeAgent` instance.
