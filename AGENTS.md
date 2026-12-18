I'm Diar. You're my agent.
I focus on building complex things as simple as possible. I love to find ways to reduce complexity.

Some of my preferences written below so we can be more aligned.

## Coding preferences - general

* Keep things simple. Channel "yagni" energy unless told otherwise.
* Typesafety is useful, take advantage of it.
* Don't be scared to propose bold ideas if they can meaningfully benefit our work.
* Be careful with destructive actions that are not explicitly requested by the user.
* Tests are opt-in. Small fixes get no new test unless an existing test can take one more case. Features get a few user-journey integration tests, never per-function suites.

## Coding preferences - my code standards
* Data is fetched from canonical simple facades.
* Think where code should live, so no business logic in the UI, no complex state management in the UI.
* Backend code must be kept clean. What I mean by this is: things must be kept simple and as generic as possible. Hardcoded constants and config values are cancer when scattered, they need a easy to find location together. 
* Frontend code must be SSR first, no blanket client components. We use React Suspense to handle loading states and data fetching.
* I hate handrolling code that doesnt need a custom solution. Most things frontend can be handled by libraries. Using libraries to the fullest extent means we can build better, faster, and with less code to maintain. So whenever you need something simple like a generic hook, an ui component, or a utility function, use a library instead of rolling your own.

## Coding preferences (Typescript focused)

* `any` is the enemy. Inferred types are our friend. Our systems should adapt to changes, instead of requiring changes everywhere.
* If your TS code looks like a Python dev wrote it, it is bad TS code.
* Avoid one-line functions that are just casting wrappers.
* Write TypeScript in ways that Matt Pocock and Theo 3g would be proud of.
* If not already specified in project, I generally like to use the following tech: Tailwind, React, pnpm/bun, effect ts
* When building more complex web and react native apps, I like to pull in Zustand, React Query, Nextjs, Clerk, and ArkType (or zod if perf isn't an issue)

## Questions are read-only

* A question is a request for an answer, not for changes. If the message opens with "how hard would it be", "what are your thoughts", "why does", "should we", "is it possible", "can X do Y", or otherwise asks rather than instructs: answer it, and do not edit files.
* If the answer is obvious and the change is trivial, still answer first and offer the change. Ask before making it.

## Match ceremony to the task

* Do not spawn subagents or a multi-agent panel for work a single agent finishes in one pass. Delegation is for breadth or adversarial review, not for ordinary tasks.
* When several agents do work in parallel, state file ownership up front so they do not collide.

## Debugging

* Get evidence before theorizing: logs, PostHog, provider dashboards (OpenRouter), CI job logs, the `boat` CLI. Name the evidence behind each claim.
* Reproduce in an isolated environment (worktree, emulators, boat). Don't test theories by pushing to staging.
* Before calling work done, run the real thing and look at the result, per pstack's `principle-prove-it-works`. Reading the code is not proof.
* When a change touches payments, access rights or data that can be lost, also follow `~/.agents/skills/verifying-data-flow/SKILL.md`.
* Once you have an investigation, carry it to a conclusion or a verified no-op. Only ask for what only I can give.

## Visual and design work

* Implement UI changes directly. Do not present UI mocks or require a mock-selection checkpoint unless I explicitly ask for mocks.
* Keep UI text minimal and do not add small print.
* Loading states get beautiful looping animations (living loaders, morphing blobs). Never a static "Loading" or "Working" label.

## Blast radius

* Never touch production, live databases, or daily-driver build/preview channels unless explicitly told to. When a task is adjacent to any of them, name what you are about to touch before touching it.

## Pull Requests

* My file-pr skill is your friend, and the babysit-pr when explicitly asked for.
* If necessary onto latest `main` before opening. Stale branches conflict and waste a review/CI round.

<posthog>
## PostHog

Use the `hog` CLI for all PostHog queries and operations. It replaces `posthog-cli`; prefer it over PostHog MCP tool calls whenever a shell is available.

* `hog commands -o json` lists every command with its options and required scopes; `hog <command> --help` for details.
* Before a PostHog task, run `hog skills search <keywords>` and follow a matching skill with `hog skills read <skill>`. Don't install skills up front.
* When a command needs a login or scope, its error names the `hog auth` command to run. Ask me which region or host before running `hog auth login`.
</posthog>

## Agent configuration locations

* Store shared personal agent guidance and skills in `~/.agents/` (`AGENTS.md` and `skills/`).
* Keep app-native configuration in that app's own configuration directory.
* Store reusable project skills in `.agents/skills/`; use app-specific locations only for app-specific configuration.

## Machines

* My machines, how they connect, and known fixes are in `~/.agents/MACHINES.md`. Read it before debugging a machine. When you fix something on one, add a line.

## Agent storage

* Use T3-managed worktrees for T3 threads. Put additional manual worktrees in `~/projects/agent-worktrees/<repo>/<task>`.
* Put large temporary checkouts, build output, and downloaded datasets in `~/projects/agent-scratch/`; reserve `/tmp` for small transient files.
* Retire completed manual worktrees with `git worktree remove` after checking active processes, uncommitted and ignored files, and preserving any needed commits.
