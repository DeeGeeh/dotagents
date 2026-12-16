---
name: verifying-data-flow
description: Attack a feature where its modules meet. Use before shipping changes to payments, access rights or data that can be lost.
disable-model-invocation: true
---

# Verifying data flow

The happy path is the cheap half. Bugs that survive tests sit at the **seams**: between two writes, two events, two modules, two roles.

pstack's `principle-prove-it-works` is the proof standard: it says how to check, this says what to check. Read it first. If it isn't in your skill list, open the newest version:

```bash
ls ~/.claude-work/plugins/cache/t3-pstack/t3-pstack/*/skills/principle-prove-it-works/SKILL.md | sort -V | tail -1
```

## 1. Map the seams

Read the spec and the feature's docs, then list every entry function, the dependencies it lets you replace, and each record it writes, in order.

Done when every stage has an entry function you can call, or a reason it can't be driven.

## 2. Stand up the runtime

Real modules and a real datastore, with **fakes** only where the code already injects a dependency. For origo, read [`ORIGO.md`](ORIGO.md).

Run the happy path once as the control. Done when it passes and you can read back every record from step 1.

## 3. Attack every seam

Start the report with this table and fill it as you go. Every row ends as a **finding**, **clean** with the state you observed, or **not run** with the reason. Reading the code is not enough for **clean**.

| Attack | What to run |
|---|---|
| Crash windows | For each pair of consecutive writes, and each claim, lock or `processing` record: store exactly what a dead process would leave, then run the retry. Is anything stuck, lost or done twice? |
| Recovery scope | Crash at each stage, not only the last. Does anything ever pick it up? |
| Event order | Deliver events late, twice and out of order, and for an older object while a newer one is live. |
| Races | Fire concurrent writers at the same record, and the user's cancel, delete or edit mid-flight. Compare stored totals with the sum of what each call reported. |
| Repeat and replace | Do it again with a new id, then undo it, then replay the first. Did the second write destroy what the first one earned? |
| Failure legs | Make each dependency fail once, stay down, and answer with a missing, unknown or delayed value. |
| Documented invariants | Check each claim in comments and docs against stored state, through every module that reads it. |
| Authorization | Use a client SDK signed in as each role, since the admin SDK bypasses rules. Send every client-supplied field with a hostile value. |
| Caps | Record the in-flight peak in the fake, and time it against serial. |
| Last mile | Open the real page signed in and confirm the result reaches the user. |

Done when no row is blank.

## 4. Judge and report

A reproduced bug is possible, not yet likely. For each finding, trace back from the trigger to what the product does today: which screen, caller, setting or outside service can cause it, and whether something else already recovers it. Then sort it:

- **Fix before shipping**: normal use triggers it, or one hostile user can, and it costs money, access or data.
- **Fix later**: real but uncommon, and someone can repair it by hand.
- **Ignore**: needs a rare coincidence or a retired path, and does little harm.

Rare but unrecoverable is **fix before shipping**. When likelihood depends on something you can't see, such as a Stripe setting or production data, name the one check that settles it.

After the table, list findings under those three headings. Each names its file and line, the observed state, the promise it breaks, what has to happen to trigger it and how likely that is. Then list the fakes, what you could not exercise, and any source edit that must not be committed.
