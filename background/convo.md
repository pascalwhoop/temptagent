



Invite team members
You said:
If you wanna, like, in 2026 right now, if you wanna build a multi-agent software building project and you wanna have like an orchestrating agent and many, many sub-agents, what are the best frameworks to do that? And I'm particularly wondering, like, I wanna leverage either codex or cursor or Claude Code as development agents that work can be delegated to, but the root agent should be like a manager or coordinator, an orchestrator that keeps the big picture and the objectives in mind. And then I think I also need a judge or some form of a critic that verifies that the work has actually been completed according to the requirements and that the development agent hasn't cut any corners because that can sometimes happen. And otherwise, like, it goes back into a loop. So the objective really is to minimize the amount of toil to the coordinator. The coordinator is supposed to really just keep all the work happening according to plan and potentially update the plan, but not be bothered with the details, right? The same way as a CEO is. And then all of the individual contributor agents, they get their work packages and then they're supposed to implement them. And then we need something like a middle manager or some form of a controller who checks that they have actually done their work. And I think these three kind of roles are, I wanna somehow orchestrate all of this. So can you tell me how to best orchestrate it? I'm gonna run this all on a local machine and they're gonna be responsible for writing software, essentially.

ChatGPT said:

Thought for 7s
Frameworks that actually fit “manager + many dev agents + critic/judge” in 2026
Best default for your setup: LangGraph

Graph/state-machine orchestration with explicit loops, branching, retries, and persistence. It maps cleanly to Manager → Workers → Judge → back to Manager without turning into spaghetti. 

Best if you want “agents chatting” out of the box: Microsoft AutoGen

Strong for multi-agent conversation patterns, role prompts, and tool-calling coordination; you’ll still want to harden the “judge” path yourself (tests, linters, diff review gates). 

Best if you’re already in the Microsoft ecosystem: Semantic Kernel

Good plugin/tool abstraction and planning patterns; less “graph-native” than LangGraph, but fine if you prefer its integration model. 

If you want lighter-weight “crew/roles”: CrewAI

Fast to prototype role-based teams; tends to need extra engineering for reliability, auditability, and complex control flow compared to LangGraph. 

How to leverage Codex / Cursor / Claude Code as worker agents locally
Treat the coding agents as external executors behind a stable orchestration API:

Codex CLI as a worker you can invoke per task in a repo subdir. 

Cursor headless CLI for non-interactive runs (scripts/CI style). 

Claude Code as a worker; can be driven against an Anthropic-compatible endpoint and can run with Ollama-backed compatibility in some setups. 

A concrete orchestration pattern that minimizes coordinator toil
Implement this as a stateful loop (LangGraph/AutoGen both work):

Manager (planner)

Produces a work plan as a queue of small, verifiable work packages:

target files/areas

acceptance criteria

commands the judge will run

“definition of done” (tests, lint, typecheck, docs, etc.)

Worker (coding agent)

For each package, call one worker backend (Codex CLI / Cursor headless / Claude Code) with:

strict scope (“only touch X/Y, do not refactor unrelated code”)

required outputs (diff summary + what commands were run)

Judge (hard gates, non-LLM first)

Deterministic checks:

unit/integration tests

lint/format

typecheck

build

targeted grep/assertions for requirements

Failures produce a structured report (logs + failing assertions + suspected files).

Critic (LLM-based review, optional but useful)

Only after deterministic gates:

review diff vs requirements

look for corner-cutting (untested paths, skipped edge cases, suspicious deletions)

enforce “no unrelated changes”

Output is either PASS or FIX, with explicit, testable feedback.

Loop

If Judge fails: send the failure bundle back to the same worker with only the failing evidence.

If Judge passes but Critic says FIX: open a smaller follow-up package.

Stop when all packages are PASS.

Two pragmatic reliability moves that matter on a local machine
Isolate work per package: each task runs in its own git branch/worktree or temp checkout; only merge when Judge+Critic pass. This prevents cross-task contamination and makes rollback trivial.

Make the “judge” the source of truth: the manager never “trusts” claims of completion, only green gates and explicit acceptance checks.

If you want this with minimal custom glue
LangGraph orchestrator + tool wrappers that call Codex CLI / Cursor CLI / Claude Code is the cleanest “CEO + middle manager + ICs” mapping. 

If you specifically want Codex CLI plus built-in child-agent orchestration features, there are community forks extending it in that direction (useful reference even if you don’t adopt it). 

Recent context on coding agents in dev workflows
GitHub adds Claude and Codex AI coding agents

theverge.com
GitHub adds Claude and Codex AI coding agents
2 days ago

You said:
Okay, so I'm not a big fan of Langraph. I would actually much prefer something like temporal to manage these things. And the way I'm thinking about it is, you have like a high-level workflow, which is the development project. And then I guess you have a starting specification. And then, yeah, maybe can you briefly search how the documentation of temporal defines activities and workflows and whatnot? Because I think what we need is we need to build this harness, which is the idea that agents have access to subfolders. So the harness essentially instantiates for an individual worker, a worktree, and then says, okay, here's your state, right? Here's the file system you have access to. You only have access to that area of the file system, not anything else. And I need you to do all of your work. Here's the requirements. And here's the completion criteria. And then tell me when you're done. And when you're done, also, like, don't commit anything. The committing will happen for you. So then, but make sure that the git state is clean and that you have git ignored everything that shouldn't be committed, et cetera. And then the harness takes that work, commits it. The agent, I guess, also still before finishing, it says, like, here's my output message. So the agent does give the commit message, but it doesn't actually do the commit at the end. The harness then does the commit. And then hands over to the judge. The judge evaluates the output against the requirements, the completion criteria, and if the judge isn't happy with the outputs, then it triggers the development, the developing agent again in kind of a loop and says, of course, it's a new agent instance in this case, but it says, here is what you've built in the previous iteration. These were your requirements. I am not happy with the, so it kind of says like, what am I not happy with? What do you still have to fix? And then the agent gets an opportunity to fix it. And maybe we can say like, this loop can happen at most five times, because if it can't be fixed after five rounds, then that whole arm says, okay, actually, no, we can't solve this. We need someone to intervene. And so that is kind of the one arm of the work tree. And then let's say, the happy path, the work has been completed. Then we integrate that back into the main code base. And any job or any task that required this step to complete can now be kicked off, right? So you have some form of a DAG with like fork outs of task dependencies. The only cycles can happen inside of a specific work package, because there is a cycle between... The developer and the judge, but they act as a unit and then they compartmentalize the cycle, but outside it should be a DAG, because we're essentially trying to get through all of our pieces of work. Um, yeah. And so, yeah, can you help me think through this? Like, what am I forgetting?

ChatGPT said:

Thought for a couple of seconds
Temporal’s core split is:

Workflow: durable orchestration code that must be deterministic and can run “effectively once” despite crashes by replaying event history. 

Activity: normal, non deterministic code that does side effects, can be long running, and is governed by timeouts, heartbeats, retries. 

Now map your design onto Temporal primitives.

A clean Temporal mapping of your agent harness
1) Project workflow (the DAG)
ProjectWorkflow

Input: spec, repo ref, global constraints.

Computes the work DAG and spawns one child workflow per work package.

Waits for required children, then triggers dependents.

This is your outer DAG. No cycles here.

Use Child Workflows for work packages rather than doing everything inside one workflow, because you get isolation and clean failure semantics. 

2) Work package workflow (the only loop)
WorkPackageWorkflow(package_id)
State: attempt_count, worktree_path, requirements, acceptance criteria, prior judge feedback.

Loop:

SetupWorktree activity: create isolated worktree, apply sparse checkout / permissions, mount sandbox.

RunDevAgent activity: invoke Codex/Cursor/Claude Code in that sandbox with the package requirements. It must return:

structured summary

proposed commit message

list of commands run

VerifyCleanGit activity: ensure no untracked junk, no ignored violations, etc.

CommitByHarness activity: harness commits (agent never does).

Judge activity: runs deterministic checks (tests, lint, typecheck, custom assertions).

If fail and attempt_count < 5: loop with judge feedback.

If fail at 5: mark this package as “needs human”.

If pass: return commit SHA + artifact metadata to parent.

Temporal gives you built in retry policies, but your “max 5 rounds” is application logic, separate from Temporal retries (which are for transient failures). 

3) Integration
Back in ProjectWorkflow:

When a package child returns success, trigger an IntegrateCommit activity (merge/rebase onto main integration branch, resolve conflicts, run a final check suite).

Then unlock downstream packages.

What you’re likely forgetting
Determinism constraints in Workflow code
Anything that inspects the filesystem, runs git, calls CLIs, reads clocks, etc. must be in Activities, not Workflow code, because Workflows replay and must be deterministic. 

Timeouts + heartbeats for long running agent runs
Your dev agent and judge steps can be long. Model them as long Activities with:

Start to Close / Schedule to Close timeouts

Heartbeats so the system can detect stuck workers and deliver cancellation promptly

Retry policy only for transient infra failures, not for “bad code”. 

Cancellation and cleanup
If the parent cancels a package, you need a cleanup path:

Use Activity cancellation plus heartbeats so cancellation is observed.

Always run a CleanupWorktree activity in a finally style block (best effort). 

Event history growth
A project sized workflow that does lots of steps can accumulate huge history. Use Continue As New at sensible boundaries (per package loop or per N completed packages) while carrying forward only the state you need. 

Concurrency limits and resource scheduling
You need explicit controls to avoid spawning 50 worktrees and melting the machine:

Task queues per role (dev agents vs judges)

Worker level concurrency limits

Optional rate limiting in activities

Message passing for “human in the loop”
When a package hits “needs human”, don’t block forever. Pattern:

Child returns a “blocked” status.

Parent workflow exposes a way to resume via Update or Signal, so you can inject a decision or patch. Queries are read only; Updates are tracked write operations. 

Idempotency
Activities may run more than once (retries, worker crashes). Make them idempotent:

worktree creation keyed by (workflow_id, attempt)

commit step checks whether the commit already exists for that attempt before creating another. 

Practical shape of your “roles”
Coordinator/CEO: ProjectWorkflow (planning + dependency scheduling).

IC dev agent: RunDevAgent activity (external CLI agent, sandboxed).

Controller/Judge: Judge activity (deterministic gates) plus optional Critic activity (LLM review), with Judge as the hard authority.

That’s the minimal set of Temporal concepts needed to implement what you described.


You said:
Okay, so I do love the work package workflow logic. I'm just curious, how would you mount the sandbox and how can you still, even despite the sandboxing, still make sure that the agent can do all of their work? So what I found, if you have, I forgot what the tool is called, but on macOS and I think Linux as well, there's a sandboxing tool, I think. I forgot the name. But there's a commonly used sandboxing library. And at least on macOS, I found it problematic because it doesn't have access to dot config files or cache files in the home path directory. And so NPM install would usually fail because the agent was trying to access files in the home directory and then that would cause issues. So I'm wondering if there's a more elegant way to do the sandboxing, but I'm really not sure what would be the elegant way. Maybe something like a Docker container with a whole bunch of folders mounted into the container, so you can have shared NPM caches, UV caches, all these kind of development caches, as well as the configurations for codecs and cursor and all of these authentication libraries that you need, or like all the libraries that you need authenticated. Yeah, I don't know. Do you have a better idea? I'm very curious what your thought is there. Otherwise, I really love that sub workflow. Yeah, I understand that all the file system bits must be in activities. I guess the whole agent SDK invocation is one giant activity though, because we can't wrap every single file in touching as an activity. So I think our unit or our atomic unit of activity there would be inside of the work package workflow. Like each agent invocation would be a package, would be an activity, like the steps you had outlined above, but not each file read or write, because that would be way too granular, and I think that wouldn't lead anywhere anyways, because we would have to Manually reconstruct the agent state, like, imagine every LLM invocation and every LLM response would be an activity. I think that's insurmountable to manage in temporal. Yeah, let me know if what I just suggested also helps with the event history growth, because I don't know if it, yeah, how big it would be in that case, because these work packages, nowadays they can be pretty big, right? You can have an agent work for 10, 15 minutes, and then that's only one event, I guess. India, I agree. Let's maybe just by default say we'll have a concurrency of eight max. Yeah, I also agree that message passing to the human and asking for clarification questions. I guess we need like a mini UI on top of. the temporal system where the human essentially says, okay, this is the project I want you to do and this is what I need you to build, and then having messages be passed back to them. Funnily enough, it feels like everything ends up still looking like a chat interface, but then behind the scenes, all this crazy shit happens.

ChatGPT said:

Thought for 6s
Your instinct is right: the “OS sandbox” approach (macOS sandbox-exec, Linux equivalents) is usually the wrong abstraction for dev agents because real builds want home dir state, caches, credentials, and lots of normal toolchain behavior.

1) macOS and Linux sandboxing reality check
On macOS, sandbox-exec is deprecated and there is no well supported third party story for crafting arbitrary custom sandboxes, which is why it’s painful for dev tooling. 

On Linux, user namespace sandboxes like bubblewrap exist and work, but they still require you to design a filesystem view that includes the right caches and config. 

Firejail is another namespace and seccomp based option, but same core issue: you must deliberately permit the stuff toolchains assume. 

So yes, the elegant way is usually containerization, not OS sandbox rules.

2) Best practical pattern: rootless container per work package, with controlled mounts
Use a container (Docker, Podman) as the sandbox boundary, and mount only what’s needed:

Mounts

Repo worktree: read write, single directory, like /repo.

Tool caches: a small set of host dirs mounted into container paths:

npm cache

uv/pip cache

cargo, go, gradle, etc as needed

Credentials/config: mount read only, ideally only the specific files needed (not entire $HOME).

Why it works

You avoid the “blocked home dir” problem because you explicitly provide a container home with whatever dotfiles and caches the toolchain needs.

You can keep the sandbox tight: agent can only write inside /repo and designated cache dirs.

Docker explicitly supports persistent cache mounts for builds, which is the same concept you want for repeated agent runs. 

Podman rootless is viable too, but caching behavior can be trickier in some setups. 

3) How to stop “agent escapes” while still letting it build
Inside the container, enforce these constraints:

Filesystem

Make everything read only except:

/repo (the worktree)

/tmp

explicit cache directories

No mount of host root, no Docker socket, no SSH agent socket, no kubeconfig unless you truly need it.

Network

Default deny outbound network for most packages.

Allowlist when required (npm registry, pypi, git fetch) and ideally pin to domains. If you can’t do allowlisting cleanly, allow network only during dependency install steps and disable for the rest.

Process

Run as non root, drop capabilities, no privileged mode.

CPU and memory limits so one runaway build doesn’t eat the machine.

This is the main tradeoff: builds “just work” when you provide a sane HOME and caches, and security comes from minimizing what you mount and what network you allow, not from trying to emulate a perfect syscall sandbox.

4) Temporal granularity and event history
Your proposed granularity is correct.

One “dev agent invocation” as an Activity is fine. Workflows stay small and deterministic.

Event history growth is dominated by how many steps and iterations you record, not by how long an Activity runs. A 15 minute Activity is still a couple of history events.

Store large logs and artifacts outside Temporal history (files or object store) and keep only pointers plus summaries in Workflow state. If you don’t, you will inflate history fast.

If you do expect lots of packages or many iterations, use Continue As New at the work package boundary or every N packages.

5) Things to add to your harness spec
You already have the core loop. Add these or you will get operational pain:

A “toolchain contract” per repo: what caches exist, what env vars set (XDG_CACHE_HOME, NPM_CONFIG_CACHE, etc.), what registries are allowed.

A “no secrets in diff” gate: scan the patch and commit message for credentials and known patterns before commit.

A “no unrelated changes” gate: enforce allowed paths per package and fail the judge if the diff touches anything else.

A “dependency install mode”: deterministic installs, locked versions, no global installs.

That’s the shape that keeps sandboxing strict without breaking normal dev behavior.


You said:
And maybe before you do, could you check if there is a Codex SDK the same way that there's a CloudCode SDK? Because, yeah, I'm curious which one, if there's one for Codex as well, then I wonder if we can use them interchangeably, or we could even use them both and we can compare the performance. But yeah, I've used Claude Code a lot. I've recently been quite delighted with Codex, so I'm also curious to try that if they have an SDK that allows you to work the same way as Codex does in this agentic setup.

ChatGPT said:
Yes. There is a Codex SDK designed specifically to let you programmatically control Codex agents, similar in intent to the Claude Code SDK / MCP-style integrations.

OpenAI publishes an official Codex SDK you can install and call from your own code (TypeScript/Node) to start threads and drive Codex programmatically, more flexible than using the CLI alone. It uses @openai/codex-sdk. 

There’s also a Python wrapper package (openai-codex-sdk) that wraps the Codex CLI for scripting with environment control. 

The Codex CLI itself is open source on GitHub and supports programmatic control via its binary, but the SDK gives you a structured API instead of shelling out manually. 

OpenAI’s docs also show how to expose Codex as an MCP server so you can integrate with their Agents SDK or other MCP-aware orchestrators to build multi-agent workflows. 

So you can integrate Codex in a similar way to Claude Code via an SDK, and you can even unify multiple coding–LLM backends (Codex, Claude, Gemini) through community tooling like Headless Coder SDK for switching backends behind a common interface. 


You said:
Okay, so we've got everything we need, right? So can you create a detailed product specification with all the different modules and components so that we can have a single agent build this entire system? Because of course we need to bootstrap this, right? So we'll have one long-running agent build this whole system, and then we can use this system to either improve itself or build other systems. Now, what I think we still need is two things. One is, I think this system should also be able to take, to be able to not just build greenfield solutions, but also deal with building something that is a bit more iterational or iterative. So let's say a V2 of this system, right? So to, let's say we point this system at the code base of itself, then it should be able to improve itself, given new user requirements. And the second thing is that for the initial agent that is going to build this, we need a set of completion criteria and definitions of how to test its own construction, because, yeah, I'm definitely thinking of like component tests to start with. And then maybe even, no, let's do the end-to-end test. I'll do manually at first, because I think immediately jumping to fully self-autonomous testing, I think that's a bit too much to ask.

ChatGPT said:
Product spec: Local Temporal-orchestrated agentic software builder
Goal
Build a local system that:

Executes a project as a DAG of work packages.

For each work package, runs a Dev Agent in a sandboxed worktree, commits via harness, then runs a Judge (and optional Critic), looping up to N times.

Supports greenfield and iterative work on existing repos, including self-improvement (system pointed at its own repo).

Minimizes coordinator toil: coordinator only plans and routes based on Judge outputs.

Non-goals (v1)

Fully autonomous end-to-end acceptance testing.

Multi-host/distributed execution.

Perfect security sandboxing for arbitrary untrusted code (we aim for “developer workstation safe enough”, not hostile code execution).

System architecture
High-level modules
API + UI

Project Planner

Temporal Orchestrator (Workflows)

Harness (Activities)

Agent Runtimes (Dev Agents)

Judge + Critic

Repo/Worktree Manager

Artifact Store + Logs

Policy Engine

Observability

Config + Secrets

1) API + UI
Responsibilities
Accept new project requests (spec, repo, constraints).

Show project graph, package status, logs, diffs, judge reports.

Human-in-the-loop controls: approve plan, override, provide clarifications, unblock “needs human”.

Interfaces
HTTP API (local): POST /projects, GET /projects/:id, GET /packages/:id, POST /packages/:id/actions

Event stream (SSE/Websocket) for live logs and state transitions.

Minimal UI: web app or TUI, but web is better for diff + logs.

Data model (minimal)
Project: id, repo_url/path, base_ref, spec, constraints, status

Package: id, project_id, title, allowed_paths, requirements, acceptance, deps, status, attempts, last_commit, judge_report

Action: approve_plan, add_clarification, retry, mark_done, abort

2) Project Planner
Responsibilities
Convert a “starting specification” into:

a package DAG

each package has: scope, acceptance criteria, required checks, dependencies, estimated size

For iterative mode: ingest repo state, recent issues, existing architecture constraints.

Planner outputs (strict schema)
PlanV1:

packages: [{id, title, description, allowed_paths[], inputs, outputs, acceptance[], judge_commands[], deps[]}]

global_commands: lint/test/build baseline

repository_contract: languages, package managers, lockfiles, required env vars

risk_notes

Key design point
Planner never touches filesystem directly inside workflow code. It can run as:

An activity that reads repo structure and produces a plan.

Optionally supported by a “Repo Inspector” tool that summarizes structure for the planner.

3) Temporal Orchestrator
Workflows
A) ProjectWorkflow(project_id)
Steps:

Validate request

Generate plan (activity)

Persist plan

Execute DAG:

Start WorkPackageWorkflow child workflows when deps are satisfied

Limit concurrency (default 8)

Integrate successful package commits into integration branch

Final report + mark complete

Continue-as-new strategy:

continue as new every K completed packages (configurable) to cap history.

B) WorkPackageWorkflow(project_id, package_id)
Loop up to max_attempts (default 5):

Setup worktree

Run dev agent

Validate git cleanliness + scope

Harness commit

Judge

If fail: feed back report and retry

If pass: return commit SHA + metadata

On max attempts failure: return “needs_human” with last report.

Messaging
Use Temporal Signals/Updates for:

clarifications injected by human

manual approvals (optional)

abort/skip package

4) Harness (Temporal Activities)
All filesystem, container, git, CLI runs go here.

Activities
CloneOrFetchRepo(repo_ref)

CreateWorktree(project_id, package_id, attempt)

creates isolated directory

checks out base ref (integration branch head or specified ref)

PrepareSandbox(worktree_path, toolchain_contract)

builds container execution context (or local sandbox mode)

RunDevAgent(agent_backend, worktree_path, package_spec, context_bundle)

returns structured output:

summary

proposed commit message

commands run

files changed

notes / assumptions

EnforceScope(worktree_path, allowed_paths[])

fail if diff touches forbidden paths

EnsureGitCleanExceptChanges(worktree_path)

no untracked junk except allowed build artifacts rules

RunPreCommitHooks(worktree_path) (optional)

CommitChanges(worktree_path, commit_message, author="harness")

RunJudge(worktree_path, judge_commands[], acceptance[])

CleanupWorktree(worktree_path)

Idempotency rules
Worktree path derived from (workflow_id, run_id, attempt).

Commit activity checks if a commit already exists for attempt (tag or note file) before creating a new one.

5) Agent Runtimes (Dev Agents)
Goal
Swappable agent backend with a common interface.

Backends (v1)
codex_cli

claude_code

cursor_headless (if reliable in your environment)

Common interface
Input:

repo summary (optional)

package spec

judge feedback from last attempt (optional)

strict operational contract:

only edit within allowed paths

do not commit

keep working tree clean

report commands run + assumptions

Output schema:

DevResultV1:

commit_message_suggestion

work_summary

files_changed[]

commands_run[]

notes

needs_clarification? + questions (if stuck)

6) Judge + Critic
Judge (hard gate)
Deterministic, repo-provided commands:

unit tests, lint, typecheck, build

Plus package-specific assertions:

“file exists”, “symbol present”, “API returns shape”, “no TODO left”, etc.

Outputs:

JudgeReportV1:

pass/fail

failing commands + logs pointer

acceptance criteria verdicts

diff stats

remediation bullets (structured)

Critic (soft gate, optional)
LLM review of diff + judge pass

Checks:

corner cutting, missing edge cases, poor tests, excessive scope

Output is still structured and feeds back into retry loop if enabled.

7) Repo/Worktree Manager
Responsibilities
Worktrees, integration branch, merge strategy.

Conflict handling policy:

v1: if merge conflict, mark “needs human” with conflict info

v2: attempt auto-rebase + rerun judge

Branching model (recommended)
main (user-controlled)

integration (system-controlled)

per package: worktree checkout from integration head

8) Artifact Store + Logs
Local-first:

artifacts/

per project/package/attempt:

agent transcript (sanitized)

command logs

judge logs

patch/diff

metadata json

Workflow state stores only pointers + summaries, not raw logs.

9) Policy Engine
Central place for rules:

allowed_paths enforcement

max attempts

concurrency

network policy (container)

forbidden patterns scan (secrets, keys)

dependency install policy (lockfiles required, no global installs)

10) Observability
Structured logs with correlation ids: project_id, package_id, attempt

Metrics:

package success rate

retries distribution

average duration per activity

judge failure causes

Tracing optional.

11) Config + Secrets
Config file per repo: toolchain contract, judge commands, caches to mount.

Secrets:

prefer local keychain / env injection at runtime

never write secrets into worktree or artifacts

Redaction pass for logs.

Sandboxing design (v1)
Default mode: container-per-attempt
Run dev agent and judge inside container.

Mounts:

worktree at /repo (rw)

caches (rw) mounted explicitly (npm/uv/pip/etc.)

minimal config (ro) mounted file-by-file (not full home)

Container user non-root.

Optional network modes:

on for dependency install packages

restricted (allowlist) if you implement it

off for pure refactor/test tasks

Fallback mode: local process sandbox
Only for teams who can’t containerize.

Still enforce allowed_paths via git diff checks and denylist scanning.

Consider this “best effort”, not a security boundary.

Iterative work and self-improvement
Iterative mode
Project request includes:

repo path/ref

change request (feature/bug/refactor)
Planner runs “Repo Inspector” activity to produce:

architecture summary

hotspots (files touched most, failing tests)

constraints (languages, toolchain)

Then it emits packages that prefer:

smaller diffs

existing patterns

tests-first where possible

Self-improvement mode
Same as iterative mode, but with guardrails:

System cannot modify:

the secrets/config loader without explicit approval

sandbox policy defaults without explicit approval

judge gates to be less strict without explicit approval

Mandatory final “manual review checkpoint” for bootstrap version upgrades.

Completion criteria for the bootstrap agent
Definition of done (v1)
You can run: run_local.py create-project <spec> --repo <path>

System generates a plan and shows it in UI.

System executes at least 2 packages with dependency ordering.

Each package:

creates a worktree

runs dev agent backend (at least one implemented)

commits via harness

runs judge

loops on failure up to max attempts

Concurrency cap works (8).

Allowed paths enforcement works (attempt fails if agent edits outside scope).

Artifacts are persisted per attempt.

“Needs human” path works and is surfaced in UI with logs and diff.

Integration branch accumulates successful commits and final judge passes.

Component tests (automated)
Plan schema validation.

Worktree creation idempotency.

Scope enforcement with synthetic diffs.

Judge runner parses command outputs and produces JudgeReportV1.

Artifact store writes and reads.

Agent backend adapter: mock runner producing deterministic edits.

Manual end-to-end test checklist (initial)
Create a tiny demo repo with:

one failing test

one small feature request

Spec: “Add function X and tests, fix failing test Y”.

Run system with dev agent enabled.

Confirm:

worktree created

agent edits only allowed paths

harness commits

judge fails once, loops, then passes

integration branch contains final commits

UI shows attempt logs and final status

Build plan as packages (for the bootstrap single agent)
Package 1: Repo inspector + toolchain contract format
Package 2: Temporal workflows skeleton (ProjectWorkflow, WorkPackageWorkflow)
Package 3: Worktree manager activities
Package 4: Artifact store + logging correlation
Package 5: Judge runner + report schema
Package 6: One agent backend adapter (pick Codex CLI first)
Package 7: Scope enforcement + git cleanliness checks
Package 8: Simple UI + API (project creation + status + diff/log viewer)
Package 9: Concurrency controls + needs-human flow
Package 10: E2E demo repo + manual test script

This is sufficient to bootstrap, then iterate with the system on itself.





