# Machines

Human-maintained. Agents read this file but never edit it.

My Tailscale tailnet. Use hostnames.

* `diar-work`: laptop, daily driver. PopOS 24.04 COSMIC, user `diar`. Runs the T3 desktop app and t3boat.
* `diar-home`: always-on home box. `ssh diar-home` (user `dee`).
* Boats are disposable: use the `boat` CLI (`boat run --type large --push .` for one-off checks) and delete any you create after. New boats start from the Boat environment `base`, which runs dotagents' `boat-setup.sh`.

## Services

* OpenSEO on diar-home: Docker Compose in `~/projects/open-seo`, tailnet only at https://diar-home.tail9e83ae.ts.net:8453, MCP at `/mcp`.
* Sherpa: web app on Vercel (`legit-ai/legit-sherpa`), agents on diar-home (`sherpa.service`, user unit, port 4700), database on Supabase. Keep `vercel` at 62.2.0; newer versions break Sherpa's log parsing. This is a work (Legit AI) related service that is essentially a mini software factory.
* SIMP: basically same as sherpa as far as functionality, but targetted towards my sidehustle company Origolearn and its codebase.
* diar-work reaches diar-home's port 3000 at `127.0.0.1:13000` via `systemctl --user start diar-home-tunnel`.

## Known fixes

* aos-v2 on diar-work: `npm run db:up` in `~/legit/repos/aos-v2` starts Postgres on 5433. In a worktree, export `PGHOST=127.0.0.1 PGPORT=5433 PGUSER=aos PGPASSWORD=aos`.
* Docker on diar-work starts on first use. If agent shells get `permission denied` on docker.sock, use `sg docker -c "..."`.
* diar-home git over SSH needs the desktop session logged in; the key lives in its keyring.
* Boat sleeps a machine mid-run: run `boat extend <id> --hours <n>` for long jobs.

## Claude accounts

* Company seat: T3 provider `claudeWork` with config dir `~/.claude-work` (shared files symlinked into `~/.claude`). Log in with `CLAUDE_CONFIG_DIR=~/.claude-work claude auth login`.
