# chapter-04-subagent-context-session-management

Exam focus: structured context injection + claim–source mapping + session resume / fork / fresh
Syllabus: **1.3** subagent invocation, **1.7** session state

## The context problem
Sub-agents **do not talk to each other**. They do not inherit coordinator history.

Every spawn starts with **zero memory**. The Task prompt is the entire world.

If the coordinator does not inject findings into that prompt, the spoke hallucinates or writes a generic report. #1 multi-agent mistake.

## Structured context passing
Bad: `"Here are the previous agents' findings. Synthesize a report."` — findings are not in the prompt.

Good: coordinator builds a **JSON array of findings** (claim, source URL, title, page, retrieved_at, confidence) → `json.dumps` into the synthesis prompt → pass via **Task**.

Same Task tool. Just a complete prompt.

## Preserving attribution (claim–source mappings)
Summarizing 10 web results into a paragraph **drops sources**. Final report has zero traceable citations. Exam + interview topic.

Fix: pass an object of **claim–source pairs**, not prose.

- each claim: `claim_id`, `text`, `source_id`, `confidence`
- each source: `source_id`, URL, title, date
- pass the **whole object**. Never extract claims and drop sources.

## Handling conflicting sources
Two sources disagree → do **not** pick one. Do **not** let a sub-agent silently resolve.

- add a `conflicts` array (`conflict_id`, topic, both claims + source IDs)
- mark resolution as **unresolved**
- **escalate to the coordinator** for the final call

Exam pattern: annotate both with attribution → pass to coordinator.

## Session management (3 patterns)

### 1. Named session resumption
Continue the same sequential task.

- start: `claude --session-name <name>`
- resume named: `claude --resume <name>`
- resume most recent: `claude --resume`

**Always declare what changed** (files modified, deps updated). The agent cannot detect this. Exam: never resume without stating changes.

### 2. Fork session
Git-branch idea for agents. Shared baseline, independent exploration.

Use when comparing **parallel architectures / approaches**. Not for a targeted file update.

Each fork gets the same baseline context, then diverges. Original session is untouched.

### 3. Fresh start
Resume when prior context is **still valid**.

Start fresh when tool results are **stale** or a huge context is degrading reasoning (e.g. 80% of the codebase changed).

If you inject a prior-findings summary into a fresh session, frame it as **hypotheses to validate**, not established facts.

## Decision flowchart
1. Tool results fundamentally stale? → **fresh** + inject as hypotheses
2. Comparing parallel approaches? → **fork**
3. Same sequential task, small file changes? → **`--resume`** + name the changed files

## Architectural anti-patterns
| Don't | Do |
|---|---|
| Pass prose summaries between agents | Structured objects with claim–source maps |
| Sub-agent silently resolves source conflicts | Annotate both, mark unresolved, escalate |
| Fork for a targeted file update | Resume (or fresh if heavily stale) |
| Resume a heavily changed codebase | Fresh session |
| Resume without stating what changed | Explicitly declare file/requirement changes |

## Sample exam scenarios
**Attribution lost** (web results summarized to prose before synthesis) → require structured claim–source mappings.

**Codegen, analysis 3 days ago, one module just refactored** → `--resume` + name the changed files for targeted reanalysis.

**Analysis a month ago, several modules changed** → fresh session (inject prior summary as hypotheses).
