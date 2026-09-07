# Probing origo

Concrete mechanics for step 2, plus the traps that cost time. Paths are relative to `apps/web` — run everything from there.

## Worktree

`EnterWorktree` branches from HEAD (`worktree.baseRef: head`), so a feature-stack branch carries over intact. `node_modules` and `.env.local` are already present in a fresh worktree; no install needed.

## Emulators

```
pnpm exec firebase emulators:start --only firestore,auth,storage --project demo-nodiff
```

Ports 8080 (firestore) / 9099 (auth) / 9199 (storage) / 4000 (UI). `firebase.json` points at `firestore.rules` and `storage.rules`, so the emulators **enforce** them — that is what makes the client-SDK authorization probe worth writing.

`.env.local` already sets the emulator flags. `lib/firebase/admin.ts` sets `STORAGE_EMULATOR_HOST` lazily on first use, so admin Storage lands in the emulator without extra env.

## Seeds

```
pnpm exec tsx --tsconfig tsconfig.scripts.json scripts/seed-e2e-authed.ts
USE_FIREBASE_EMULATOR=true pnpm exec tsx scripts/concept-bank/seed-concept-bank.ts
```

The first gives a teacher (`e2e-teacher-uid`, `e2e-teacher@example.com` / `e2e-password-123`), a classroom, a browsable topic with published tasks, and a ready lesson — the constants live in `e2e-playwright/fixtures.ts`. The second writes 1051 concepts. Seed the bank **first** if anything hydrates concepts, or the topic seed logs "Missing concept IDs".

The seeded bank carries `content.fi` only (`LANGS = ["fi"]` in the seed script), so an English-prose path looks emptier locally than in production.

## Running server-only modules from a script

```
pnpm exec tsx --tsconfig tsconfig.scripts.json scripts/dev/<probe>.ts
```

`tsconfig.scripts.json` stubs the bundler-virtual `server-only` / `client-only` / `next/cache` modules. Without it, every `import "server-only"` throws. Start the probe with `import "dotenv/config"` + `loadEnvConfig(process.cwd())` so `.env.local` is loaded before `lib/firebase/admin` initializes.

## Making telemetry visible

`captureServerEvent` no-ops without `NEXT_PUBLIC_POSTHOG_KEY`. Add a temporary line at the top of it in `lib/analytics/posthog-server.ts` that logs behind an env flag — the feature's own event names then narrate the run. Flag this edit in the report; it must not be committed.

## Authenticated page fetch (SSR check, no browser)

```
ID=$(curl -s -X POST "http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=fake-api-key" \
  -H 'Content-Type: application/json' \
  -d '{"email":"e2e-teacher@example.com","password":"e2e-password-123","returnSecureToken":true}' | jq -r .idToken)
curl -s -c cookies.txt -X POST http://127.0.0.1:3000/api/auth/session \
  -H 'Content-Type: application/json' -d "{\"idToken\":\"$ID\"}"
curl -s -b cookies.txt http://127.0.0.1:3000/<path>
```

`pnpm dev` compiles on demand: the first fetch of a route takes 1–2 minutes, warm fetches ~2s. Fetch twice and quote the warm number.

The Chrome extension may refuse to attach to `localhost:3000`. The client-SDK probe below covers the same wiring (rules + snapshot delivery) without it.

## Client SDK in Node (rules + listener probes)

Sign in with `firebase/auth` against the auth emulator, then:

- **Firestore needs long polling** — `initializeFirestore(app, { experimentalForceLongPolling: true })`. With plain `getFirestore` the listener silently delivers nothing, which reads exactly like a rules denial.
- **Prefer `getDoc` over `onSnapshot`** for allow/deny questions: an error is unambiguous, a listener that stays quiet is not.
- `isTeacher()` in `firestore.rules` reads `users/{uid}.role`, not a custom claim, so a plain email/password sign-in is enough.
- Storage: `connectStorageEmulator(storage, "127.0.0.1", 9199)` and `uploadBytes` — the only way to prove which prefixes a client can write.

## Fixtures worth reusing

`features/teacher/lessons/extraction/__tests__/fixtures/` holds a digital PDF, a scanned PDF, and a photo — real files for the real unpackers.

## Tests as a baseline

```
pnpm exec vitest run features/<area>
```

Run the feature's own suite once so the report can say the code passes its own contracts before you report anything beyond them.
