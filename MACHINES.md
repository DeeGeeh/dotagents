# Machines

My Tailscale tailnet. Use hostnames.

* `diar-work`: laptop, daily driver. Pop!_OS 24.04 with COSMIC, user `diar`. Runs the T3 desktop app and t3boat.
* `diar-home`: always-on home box. `ssh diar-home` (user `dee`).
* Boats are disposable: create one through t3boat for a task and delete it after. There is no persistent boat.
* New boats start from the default Boat environment `base`, which clones dotagents to `~/dotagents` and runs its `boat-setup.sh` (blocking) on every start: links `~/.agents`, CLAUDE.md and skills, installs `hog`. Boat's CLI can't set setup scripts; use Dashboard > Environment or `PUT /api/v1/environments/<id>` with the full repo list.
* `diar-home` runs OpenSEO (Docker Compose in `~/projects/open-seo`, `COMPOSE_FILE=deploy/standalone/compose.yaml`) at https://diar-home.tail9e83ae.ts.net:8453 via `tailscale serve`, tailnet only. MCP at `/mcp`.

Home's port 3000 is at `127.0.0.1:13000` via `systemctl --user start diar-home-tunnel`.

## Known fixes

* aos-v2 on diar-work: Docker Engine + Compose from Docker's apt repo (noble), `diar` in the `docker` group. `npm run db:up` in `~/legit/repos/aos-v2` runs Postgres 16 on 5433; `.env.local` there holds the PG vars. In a worktree, export `PGHOST=127.0.0.1 PGPORT=5433 PGUSER=aos PGPASSWORD=aos` for the db, access and browser tests.
* Docker on diar-work starts on demand: `docker.service` and `containerd.service` are disabled, `docker.socket` starts them on first use. aos-v2 Postgres is `unless-stopped`, so it stays down until `npm run db:up`.
* Agent shells on diar-work may not have the `docker` group applied even though `diar` is in it (`permission denied` on docker.sock). Run docker through `sg docker -c "..."`, e.g. `sg docker -c "docker compose up -d --wait"` for debt-squared Postgres on 5434.

* diar-home git over SSH fails with "Permission denied (publickey)": the key lives in the desktop keyring agent, so the desktop session must be logged in.
* t3boat shows a machine as "Deleted on Boat": `boat list --all`, `boat resume <id>` if only stopped, then restart t3boat.
* Origo pre-push fails on a boat with `bun check` "Script not found": the box has Bun 1.3.14, the repo pins 1.4.3 (`.bun-version`). Put a 1.4.3 binary on `PATH` for the push.
* Boat sleeps a machine mid-run even with an SSH session open: set t3boat `keep_awake` for long benchmarks or builds.
* Sherpa: the web app is on Vercel (`legit-ai/legit-sherpa`, https://legit-sherpa.vercel.app), the agents on diar-home (`sherpa.service`, user unit, starts at boot, port 4700 localhost only), the database on Supabase (`sherpa`, Stockholm). Keep `vercel` there at 62.2.0 (`npm i -g vercel@62.2.0`): 69.x changed the `vercel logs --json` format and Sherpa can't read it.

## Claude accounts

* Company Claude seat: T3 provider instance `claudeWork` ("Claude Work") with config dir `~/.claude-work` on every machine. `CLAUDE.md`, `settings.json`, `skills`, `agents` and `plugins` there are symlinks into `~/.claude`. Log in with `CLAUDE_CONFIG_DIR=~/.claude-work claude auth login`. The personal account stays on the default `claudeAgent` instance.
