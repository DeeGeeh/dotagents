---
name: boat
description: Use when creating and managing boat cloud sandboxes (full Linux VMs), running AI agents inside them, executing commands, managing snapshots and environments, or building multi-user platforms with one sandbox per user.
metadata:
  author: boat
  version: "1.1"
---

# boat

Every command below is checked against `boat <command> --help`. When in doubt, run `boat <command> --help`: it is the source of truth.

## Product summary

**boat** gives you full Ubuntu Linux virtual machines (sandboxes), billed per second. Use it to run commands, run coding agents (Claude Code, Codex, pi, OpenCode, Prime Agent, Kimi Code, Mistral Vibe), save and reuse snapshots, and give each of your users their own sandbox.

- **CLI**: install with `curl -fsSL https://boat.dev/install | sh`, then run `boat onboard`
- **API base**: `https://boat.dev/api/v1`
- **SDKs**: Python (`boat-sdk` on PyPI), TypeScript (`@boatdev/sdk` on npm)
- **Docs**: https://docs.boat.dev

## Quick reference

### Sandbox lifecycle

| Task | CLI | API |
|------|-----|-----|
| Create | `boat new [--ttl SECONDS] [--type SIZE]` | `POST /sandboxes` |
| List | `boat list [--all]` | `GET /sandboxes` |
| Get info | `boat info ID` | `GET /sandboxes/{id}` |
| Run command | `boat exec ID "cmd"` | `POST /sandboxes/{id}/commands` |
| Stop (snapshot, then stop billing) | `boat stop ID` | `POST /sandboxes/{id}/stop` |
| Resume | `boat resume ID` | `POST /sandboxes/{id}/resume` |
| Fork | `boat fork ID` | `POST /sandboxes/{id}/fork` |
| Delete | `boat delete ID --yes` | `DELETE /sandboxes/{id}` |

### Integrated agents

| Task | CLI | API |
|------|-----|-----|
| Prompt agent | `boat prompt ID "task"` | `POST /sandboxes/{id}/prompt` |
| List conversations | `boat conversations ID` | `GET /sandboxes/{id}/conversations` |
| Stream events | `boat events ID --follow` | `GET /sandboxes/{id}/events` |
| Steer a running turn | `boat steer ID "msg"` | `POST /sandboxes/{id}/steer` |
| Interrupt | `boat interrupt ID` | `POST /sandboxes/{id}/interrupt` |

### Saved snapshots

Saving a snapshot needs the $100+ plan. Webhooks and OpenTelemetry export need the $250+ plan.

| Task | CLI | API |
|------|-----|-----|
| Save (waits until ready) | `boat snapshot ID NAME` | `POST /named-snapshots` |
| List, with status | `boat snapshots` (no sandbox ID) | `GET /named-snapshots`, `GET /named-snapshots/{name}` |
| Create a sandbox from one | `boat new --from NAME` | `POST /sandboxes` with `from` |
| Share | `boat snapshot share NAME` | `POST /named-snapshots/{name}/shares` |
| Delete | `boat snapshot rm NAME` | `DELETE /named-snapshots/{name}` |

`boat snapshots` with no sandbox ID lists your saved snapshots first, then the automatic snapshots. `boat snapshots ID` lists only the automatic snapshots of one sandbox.

### Environments

| Task | CLI | API |
|------|-----|-----|
| List | `boat env list` | `GET /environments` |
| Show one | `boat env info NAME` | `GET /environments` |
| Create | `boat env new NAME` (safe for third parties: nothing of yours is injected; `--safe-for-third-parties false` injects your GitHub access, secrets and credentials) | `POST /environments` with optional `safeForThirdParties` |
| Set a variable | `boat env set-var NAME KEY=VALUE` | `PUT /environments/{id}/vars/{key}` |
| Set a secret file | `boat env set-file NAME PATH --from LOCAL_FILE` (or contents on stdin) | `PUT /environments/{id}/secret-files` |
| Add a repository | `boat env add-repo NAME owner/repo [--branch BRANCH]` | `POST /environments/{id}/repos` |
| Change toggles | `boat env set NAME --safe-for-third-parties true` | `PUT /environments/{id}` |
| Limit the network of its sandboxes | `boat env set NAME --network deny` (or `allow --allow X`, or `none`) | `PUT /environments/{id}` with `network` |
| Stop its sandboxes from making a port public | `boat env set NAME --inbound boat-only` (SSH stops too; use `boat exec`). To keep SSH from your address: `--allow-from IP` | `PUT /environments/{id}` with `network.inbound` and `network.inboundAllow` |
| Push the latest version to its sandboxes | `boat env upgrade NAME` | `POST /environments/{id}/upgrade` |

Every `env` change creates a new environment version. Running sandboxes keep their version until you run `boat env upgrade NAME`.

### API keys

| Task | CLI | API |
|------|-----|-----|
| Create | `boat api-key create NAME --preset ci` | `POST /api-keys/scoped` |
| List | `boat api-key list` | `GET /api-keys` |
| Rotate | `boat api-key rotate ID` | `POST /api-keys/{id}/rotate` |
| Revoke | `boat api-key revoke ID` | `DELETE /api-keys/{id}` |

Presets: `read-only`, `full-sandbox`, `ci`, `evals`, `admin`.

### Sandbox sizes

| Size | vCPU | RAM | Rate |
|------|------|-----|------|
| `small` | 2 | 4 GB | half rate |
| `default` | 4 | 8 GB | 1x |
| `large` | 8 | 16 GB | 2x, needs the $100+ plan |
| `xlarge` | 16 | 32 GB | $0.20/hour, needs the $250+ plan |

A new sandbox stops after 1 hour by default. Change it with `--ttl SECONDS` or `--no-auto-stop`.

## Decision guidance

| Scenario | Use | Why |
|----------|-----|-----|
| Run one short command | `boat exec ID "cmd"` | Returns the output. Default timeout is 30 s |
| Run a long job | `boat exec ID --timeout 0 "cmd"` or `boat exec ID --detach "cmd"` | No timeout, or runs in the background. Read it with `--status PID` / `--attach PID` |
| Keep a state to reuse | `boat snapshot ID NAME` | Kept until you delete it. Reusable as a template |
| Copy a sandbox | `boat fork ID` | Copies the newest snapshot into a new sandbox |
| Limit outbound traffic | `boat network set ID deny` or `allow --allow X` | Enforced outside the sandbox. `boat new --network` does the same at create. Docs: `/network-policy/outbound` |
| Stop code from making a port public | `boat network set ID --inbound boat-only` | Only boat connects. SSH stops; use `boat exec`. Publish a port from outside with `boat host ID PORT`. Docs: `/network-policy/inbound` |
| The same, and keep your own SSH | `boat network set ID --allow-from me` (or an IP, a CIDR range; `--add-allow-from` adds one) | Sets inbound `boat-only`. Only listed public addresses reach SSH and raw ports. The desktop and signed file URLs stay off. `403 inbound_not_allowed`: add the address from the message. Docs: `/network-policy/inbound` |
| Limit managed HTTPS to a proxy | `boat network set ID --inbound boat-only --https-allow-from PROXY_IP --wait` | Check for `enforced`. Publish from outside with `boat host ID PORT --public`. See `/network-policy/https`. |
| Run untrusted code | `boat env set NAME --safe-for-third-parties true --network deny --allow-from YOUR_IP` (or `--inbound boat-only`, without SSH) | Then `boat new --environment NAME`. Docs: `/network-policy/untrusted-code` |
| Restart a stopped sandbox | `boat resume ID` | Restores the newest snapshot, same ID |
| Run a coding agent | `boat prompt ID "task"` | Conversations run in parallel with `--new` |
| One sandbox per user | `boat env new users` + `boat new --environment users` | Each user gets the same settings |
| Share a template with another account | `boat snapshot share NAME` | The other account creates from the share code (`bsh_...`) |
| Many sandboxes at once | `boat new --count N` or `boat new --from NAME --count N` | Up to 1000 sandboxes |
| Keep a sandbox running | `boat new --no-auto-stop` | No automatic stop |

### Environments vs saved snapshots

| Need | Use | Holds |
|------|-----|-------|
| Repositories, secrets, credentials | Environment | Settings only, no disk |
| Packages, tools, built state | Saved snapshot | Full disk copy |
| Both | Environment + saved snapshot | Settings + pre-built disk |

## Workflows

### Create a sandbox and run a command

1. Create a sandbox: `boat new --ttl 3600`. The CLI waits until it is ready. Through the API, poll `GET /sandboxes/{id}` until `state` is `ready`, `idle` or `running` and `ip` or `url` is not empty. A started sandbox moves from `ready` to `idle`, so do not wait for `ready` only.
2. Run a command: `boat exec ID "npm test"`.
3. Stop it when done: `boat stop ID`. Billing stops. The data is kept 14 days.

### Run an AI agent on a task

1. Connect an AI key: dashboard > Agents & Proxying, or `boat ai --help`.
2. Prompt the agent: `boat prompt ID "add tests for the billing module"`.
3. Watch it: `boat events ID --follow`.
4. Send more instructions mid-turn: `boat steer ID "also add error handling"`.
5. Read past work: `boat conversations ID`.

### Build a multi-user platform

1. Create an environment: `boat env new users`.
2. Add what it needs: `boat env add-repo users owner/repo`, `boat env set-var users KEY=VALUE`, `boat env set-file users .env --from ./users.env`.
3. Withhold your own secrets: `boat env set users --safe-for-third-parties true`.
4. Optional: save a pre-built disk with `boat snapshot ID my-stack`.
5. For each user: `boat new --environment users --from my-stack -e TENANT_ID=acme123`.
6. Stop a user sandbox when done: `boat stop ID`.

### Save and reuse a sandbox state

1. Prepare a sandbox: install tools, configure, test.
2. Save it: `boat snapshot ID my-template`. The command waits until the snapshot is ready.
3. Check it: `boat snapshots` shows `my-template` with its status.
4. Create from it: `boat new --from my-template`.
5. Create many: `boat new --from my-template --count 50`.

## Common gotchas

- **Auto-stop**: a sandbox stops after 1 hour by default. Use `--no-auto-stop` or `--ttl`, or `boat extend ID`.
- **Command timeout**: `boat exec` stops after 30 s by default. Use `--timeout 0` or `--detach`.
- **Resume uses the newest snapshot**: you cannot resume from an older one. Save a saved snapshot to go back later.
- **Stopped data expires after 14 days**: resume, fork or save a saved snapshot before then.
- **Saved snapshots hold the disk as is**: do not leave API keys or passwords on the disk. Use environments for secrets.
- **Environments hold no disk**: use `--from NAME` to start from a pre-built disk.
- **`boat fork` uses the newest snapshot**: files written after it are not in the fork. Stop the source first, or save a saved snapshot.
- **`-e KEY=VALUE` replaces**: it overrides the environment's `KEY`, and the set you pass replaces the sandbox's current per-sandbox variables.
- **Setup scripts**: repository setup scripts run at every start (create, resume, fork). `--setup-file` runs one time, at create.
- **`provider_not_configured`**: connect an AI key first (dashboard > Agents & Proxying).
- **Sandbox does not answer**: after a kernel crash, the machine restarts by itself in about 15 s. If it still does not answer, run `boat recover ID`. It restarts the agent, then the machine; the disk is kept. If the machine is gone, it moves the sandbox to a new machine from its last snapshot, and writes after that snapshot are lost.
- **Stop is refused**: the snapshot save failed. boat keeps the sandbox running and retries. Check with `boat stop ID --status STOP_ID`. Only use `boat stop ID --force` after a stop has already failed: it loses what was written since the last snapshot.
- **Leaked API key**: run `boat api-key revoke ID` at once.
- **Scoped API key returns 403**: the key's scope does not include that action, sandbox or environment.

## Verification checklist

- [ ] **Sandbox created**: `boat list` shows the sandbox.
- [ ] **Command ran**: `boat exec ID "echo test"` prints `test`.
- [ ] **Auto-stop set**: `boat info ID` shows the expected stop time or no auto-stop.
- [ ] **Saved snapshot saved**: `boat snapshots` shows it with status `ready`.
- [ ] **Environment configured**: `boat env info NAME` shows the repositories, variables and secret files.
- [ ] **API key scoped**: `boat api-key list` shows the key with the expected scope.
- [ ] **Agent works**: `boat prompt ID "say hi"` answers (no `provider_not_configured`).
- [ ] **Stopped cleanly**: after `boat stop ID`, `boat info ID` shows `stopped`.
- [ ] **Cleanup on exit**: your script runs `boat stop ID` or `boat delete ID --yes` in its error handler.

## Resources

- Page index: https://docs.boat.dev/llms.txt
- Full text: https://docs.boat.dev/llms-full.txt
- [Quickstart](https://docs.boat.dev/quickstart)
- [CLI reference](https://docs.boat.dev/cli-reference)
- [API v1](https://docs.boat.dev/api/v1)
- [Integrated agents](https://docs.boat.dev/integrated-agents)
- [Environments](https://docs.boat.dev/environments)
- [Snapshots](https://docs.boat.dev/snapshots)
- [API keys](https://docs.boat.dev/api-keys)
