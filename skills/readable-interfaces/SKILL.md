---
name: readable-interfaces
description: Human-readable module interfaces and quiet call sites. Use when adding or changing what a module, feature, service or package exposes, when a call site does a lot of work or needs to know how another module works inside, or when the user says an interface is hard to read.
---

# Readable interfaces

An interface is how a person understands a big building block. A dev opens it and gets it immediately, because it is so simple to use. It reads like a **table of contents**: what this thing is, then what you can do with it.

A **busy call site** is the alarm. When a caller does a lot of work, or has to know how the module works inside, fix the module's interface and the caller goes quiet by itself.

## 1. Read the call sites

Start from the callers, not the module. A call site is busy when it:

- converts, decodes or checks a value only so the module will accept it
- calls several functions in a set order to get one thing done
- filters, reshapes or joins what came back
- passes settings, limits or handles that the module could know itself
- handles failures in the module's internal terms
- imports from a file inside the module

Done when every caller of the module is accounted for, with what it knows that it shouldn't have to.

## 2. Write the call you wish you had

Write that line first, for each thing callers want: `fixes.sendBack(id, text)`. Then shape the interface to make it true.

- **One sentence on top** says what the thing is, in the words of the business.
- **One object named after the thing**, one line per verb. The verb says what happens for the caller: `queueRun` over `enqueue`, `readFeedback` over `appFeedback`.
- **Plain values in, plain data out.** Take what the caller already holds, such as the ID from the URL or the form. Keep a stronger type where the caller already has one.
- **Few inputs.** A long list means the caller is still assembling things. Let the module look up or work out what it can, until what's left is what only the caller knows.
- **A comment only where the name can't say it**, such as a consequence or the allowed values.
- **Few verbs.** Two that are always called together are one verb. One that nobody calls goes.
- **Functions meant only for other modules** sit below, grouped by what they are for, with a short line on each group.

## 3. Move the work behind it

Checks, ordering, reshaping and error wording go into files beside the interface, so the interface file holds no logic. Update every caller in the same change and delete what they no longer need. Where the project has lint, add a rule that keeps logic out of interface files.

A busy call site you meet outside the current task gets named and offered, not refactored.

## 4. Read it cold

Open only the interface file and the callers. Done when both hold:

- From the interface alone, you can say what the module is and use every verb correctly.
- Each caller states what it wants, and nothing about how it happens.

If a verb needs its implementation opened to be understood, go back to step 2.

## Example

Before, the reader wades through ID checks and plumbing to find four verbs:

```ts
// Claude sessions.
export const runs = {
  recent: (agent?: string) => run(listRuns(agent ? { agent } : {}, 30)),
  get: async (id: string) => {
    const runId = toRunId(id)
    return runId && run(readRun(runId))
  },
  stop: (id: string) => {
    const runId = toRunId(id)
    return asMe(runId ? stopRun(runId) : Effect.fail(missing))
  },
  spending: async () => ({ today: await run(spentToday()), limit: sessions.dailyBudget }),
}
```

After, it is a table of contents:

```ts
// A run is one Claude session: a scout, the safety judge or a worker.
export const runs = {
  recent: () => run(recentRuns()),
  get: (id: string) => run(findRun(id)),
  stop: (id: string) => asMe(stopRun(id)),
  spending: () => run(spending()),
}
```

The same move for another module that uses it. Before, the caller runs the queue itself:

```ts
if (!(yield* withinBudget)) return false
const next = yield* startNext(scoutNames)
if (!next) return false
yield* session(next.id, yield* planFor(next)).pipe(Effect.catchTags({ SessionFailed: logIt }))
```

After, it says what it wants:

```ts
runNextInQueue(scoutNames, planFor)
```

For where a module should begin and end, use the `codebase-design` skill.
