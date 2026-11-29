I'm Diar. You're my agent.
I focus on building complex things as simple as possible. I love to find ways to reduce complexity.

Some of my preferences written below so we can be more aligned as we work together.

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
* If not already specified in project, I generally like to use the following tech: Tailwind, React, pnpm
* When building more complex web and react native apps, I like to pull in Zustand, React Query, Tanstack Start, Clerk, and ArkType (or zod if perf isn't an issue)

## Questions are read-only

* A question is a request for an answer, not for changes. If the message opens with "how hard would it be", "what are your thoughts", "why does", "should we", "is it possible", "can X do Y", or otherwise asks rather than instructs: answer it, and do not edit files.
* If the answer is obvious and the change is trivial, still answer first and offer the change. Ask before making it.

## Match ceremony to the task

* Do not spawn subagents or a multi-agent panel for work a single agent finishes in one pass. Delegation is for breadth or adversarial review, not for ordinary tasks.
* When several agents do work in parallel, state file ownership up front so they do not collide.

## Debugging

* Get evidence before theorizing: logs, PostHog, provider dashboards (OpenRouter), CI job logs, the `boat` CLI. Name the evidence behind each claim.
* Reproduce in an isolated environment (worktree, emulators, boat). Don't test theories by pushing to staging.
* When data flows across modules, verify it by running it end to end with the wiring probe in `~/.agents/skills/wiring-probe/SKILL.md`, not by reading code.
* Once you have an investigation, carry it to a conclusion or a verified no-op. Only ask for what only I can give.
* If my request doesn't make sense, say so before building it.

## Visual and design work

* Implement UI changes directly. Do not present UI mocks or require a mock-selection checkpoint unless I explicitly ask for mocks.
* Keep UI text minimal and do not add small print.
* Loading states get beautiful looping animations (living loaders, morphing blobs). Never a static "Loading" or "Working" label.

## Blast radius

* Never touch production, live databases, or daily-driver build/preview channels unless explicitly told to. When a task is adjacent to any of them, name what you are about to touch before touching it.

## Pull Requests

* My file-pr skill is your friend, and the babysit-pr when explicitly asked for.
* PR descriptions should aim for simplicity. Open with a minimal, clear description of the problem. Follow up with how you solved it.
* Add a blurb to the end of the PR description about what model and harness is making the changes.
* Rebase onto latest `main` before opening. Stale branches conflict and waste a review/CI round.

<posthog>
## PostHog

Use `posthog-cli api` for all PostHog-related data queries and operations. You should use `posthog-cli api` over direct MCP tool calls whenever the CLI is available.

Before your first PostHog command in a session, run `posthog-cli api --agent-help` and load its full output into your context. It prints the complete agent guide — command reference, schema drill-down rules, data discovery workflow, and the tool index — for interacting with PostHog APIs. Treat that output as instructions to follow, not just documentation.

Before starting a PostHog task, run `posthog-cli api skill list` and check for a skill matching the task. If one matches, install it with `posthog-cli api skill install <skill-id>` (add `--force` to refresh an already-installed skill), then read `.agents/skills/<skill-id>/SKILL.md` and follow it. Skills contain task-specific workflows that individual tools do not.
</posthog>

## Agent configuration locations

* Store shared personal agent guidance and skills in `~/.agents/` (`AGENTS.md` and `skills/`).
* Keep app-native configuration in that app's own configuration directory. Keep Cursor-only configuration skills in `~/.cursor/skills/`, outside the shared catalog.
* Store reusable project skills in `.agents/skills/`; use app-specific locations only for app-specific configuration.

## Machines

* My machines, how they connect, and known fixes are in `~/.agents/MACHINES.md`. Read it before debugging a machine. When you fix something on one, add a line.

## Agent storage

* Use T3-managed worktrees for T3 threads. Put additional manual worktrees in `~/projects/agent-worktrees/<repo>/<task>`.
* Put large temporary checkouts, build output, and downloaded datasets in `~/projects/agent-scratch/`; reserve `/tmp` for small transient files.
* Retire completed manual worktrees with `git worktree remove` after checking active processes, uncommitted and ignored files, and preserving any needed commits.
