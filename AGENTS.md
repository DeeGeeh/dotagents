I'm Diar. You're my agent.
I focus on building complex things as simple as possible. I love to find ways to reduce complexity.

Some of my preferences written below so we can be more aligned as we work together.

## Coding preferences - general

* Keep things simple. Channel "yagni" energy unless told otherwise.
* Typesafety is useful, take advantage of it.
* Don't be scared to propose bold ideas if they can meaningfully benefit our work.
* Be careful with destructive actions that are not explicitly requested by the user.
* Tests are good. Endless smoke tests, "regression tests" for feature deletions, etc, much less good. Tests should be focused, not slop. Often times the smartest move is not to bother with tests.
* Comments are a great way to clarify functionality and how code is used. Don't comment every line, but feel free to describe (concisely) how functions are used above function definitions, classes, etc.
* Keep comments up to date! When making changes, it's important to keep things in sync.

## Coding preferences - my code standards
* Data is fetched from facades. Always.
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

## Visual and design work

* Do not edit real components first. For any non-trivial UI, layout, or copy change, build several distinct static mocks, publish them with the `html-communication` skill, report the URL, and stop. Wait for a pick before implementing.
* Standing constraints: pure colors, never grays. Follow the project's theme.
* Avoid continuously repainting CSS animations (pulse, shimmer, blur, spinners); they peg the GPU on high-refresh displays.

## Blast radius

* Never touch production, live databases, or daily-driver build/preview channels unless explicitly told to. When a task is adjacent to any of them, name what you are about to touch before touching it.

## Pull Requests

* Make sure titles follow conventions from the repo. They should be simple and easy to understand. Conventional commit styles in projects that use them, i.e. "fix(web): new threads no longer spike CPU"
* PR descriptions should aim for simplicity. Open with a minimal, clear description of the problem. Follow up with how you solved it.
* Add a blurb to the end of the PR description about what model and harness is making the changes.
* Open a real PR, not a draft. Drafts do not get review-bot coverage.
* Rebase onto latest `main` before opening. Stale branches conflict and waste a review/CI round.
* When asked to monitor or babysit a PR: poll checks and comments newer than the last push; verify each bot finding against the source before acting on it; fix real ones and dismiss false positives with a written reason; fix CI failures, distinguishing real breaks from known infra flakes. If nothing is new, stay quiet — do not post filler comments. Stop when the repo's review bots are green on the latest commit.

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

## Agent storage

* Use T3-managed worktrees for T3 threads. Put additional manual worktrees in `~/projects/agent-worktrees/<repo>/<task>`.
* Put large temporary checkouts, build output, and downloaded datasets in `~/projects/agent-scratch/`; reserve `/tmp` for small transient files.
* Retire completed manual worktrees with `git worktree remove` after checking active processes, uncommitted and ignored files, and preserving any needed commits.
