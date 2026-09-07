---
name: wiring-probe
description: Validate a multi-module feature by running it — real code, real datastore, fakes only at the injection seams — and report what the logs actually show.
disable-model-invocation: true
---

# Wiring probe

Prove a feature behaves the way its spec promises by **running** it: real modules, real datastore, **fakes** only at the **seams** where the code already injects its dependencies. A **probe** is a throwaway script that drives one **phase** per module and prints every state transition, so defects arrive as observed behaviour rather than inference.

Unit tests assert contracts at the seams their author chose. A probe asserts the promises the *spec* made, across the modules nobody has yet run in one process.

## 1. Map the seams

Read the epic/spec issue and the feature's own docs before the code — they name the stages and the load-bearing decisions. Then, per module, name: its **entry function**, its injectable dependencies, and the state it writes.

Done when every stage in the spec has an entry function you can call, or is recorded as not drivable and why.

## 2. Stand up the runtime

A disposable worktree, the datastore's emulators, seed data, and whatever lets a plain script import server-only modules. For origo, read [`ORIGO.md`](ORIGO.md) — it has the exact commands, the seeds, and the traps.

Done when a one-liner reads and writes the collections the feature uses.

## 3. Probe the happy path

One phase per module, in pipeline order. Each phase logs its inputs, calls the real entry function with fakes, dumps the resulting state, and asserts the spec's promise. Keep a running pass/fail tally and print it at the end.

Make the fakes **interesting** so the defensive paths execute: a source reference pointing nowhere, an unknown enum value, a file that never uploaded, an unsupported type, a validator that disagrees, an empty model reply. A fake that only ever returns the good case proves nothing.

Turn the feature's own telemetry into log lines — its event names are the author's map of what matters.

Done when every module has a phase, every phase prints the state it produced, and the tally is green or the reds are explained.

## 4. Attack the seams

The happy path is the cheap half. Work this list; each entry is either a finding or recorded as checked and clean.

- **Crash windows** — for each pair of consecutive writes, leave the state a dead process would leave, then run the recovery path. What's orphaned, duplicated, or stuck?
- **Recovery scope** — does the sweep/retry cover every stage, or only the last one? Construct the mid-pipeline crash and watch whether anything ever picks it up.
- **Races** — fire the user's mid-flight action (steer, cancel, delete, rename) while the pipeline is still writing.
- **Caps** — instrument the fake to record in-flight peak. Is the cap saturated? Then time it against serial: contention on one hot document can make the fan-out slower than no fan-out.
- **Documented invariants** — take the claims in comments and docs (ordering, idempotence, "published immediately") and check each one against the stored state.
- **Failure legs** — the upload that never lands, the provider that's down, the field the model omitted, the language nobody inferred.
- **Authorization** — exercise the rules with a *client* SDK signed in as each role. Admin-SDK probes bypass every rule you think you tested.
- **The last mile** — render the real pages authenticated and confirm whatever streams progress actually reaches a client.

## 5. Keep the probe honest

A false finding costs more than a missed one. When an assertion goes red, suspect the probe first — a wrong collection name, a client SDK that needs different transport in Node, a timeout too short to distinguish *denied* from *not yet connected*. Confirm with a second, narrower probe that separates those outcomes, and only then call it a finding.

## 6. Report

Separate what you **ran** from what you **inferred**. Lead with what's verified — briefly, it's the boring half — then order findings by user impact, each naming its file/line, the observed evidence, and the spec promise it dents. State the fakes, the emulator, and anything you could not exercise. Say which source files you touched and which edits must not be committed.

Done when every finding carries evidence and every unvalidated area is named out loud.
