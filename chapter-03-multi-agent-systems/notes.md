# chapter-03-multi-agent-systems

Exam focus: hub-and-spoke + Task tool + context isolation

## Why one agent is not enough
A single agent does everything. That breaks in three ways:

- **Context ceiling** — tool results pile up and the window fills before the job is done
- **Sequential bottleneck** — one agent cannot run independent subtasks in parallel; latency adds up
- **Specialization gap** — jack of all trades → generic results

Fix: specialized sub-agents in parallel, each with a **scoped** context.

## Hub-and-spoke
One **coordinator**. Spokes are sub-agents.

- All traffic goes through the coordinator. Sub-agents never talk to each other (they do not even know the others exist).
- Independent spokes can run in parallel and report back.
- Sub-agents do the work. The coordinator synthesizes the **final** output.

## Coordinator does 4 jobs
1. **Decompose** — break the request into scoped pieces (which agents, how many, or none)
2. **Delegate** — spawn the right specialist for each piece
3. **Aggregate** — collect outputs and synthesize one result
4. **Handle errors** — a spoke failed; recover gracefully (stop reason / flag from that sub-agent)

Narrow / siloed final reports usually mean **bad decomposition**, not a bad spoke.

## Task tool (how spawning works)
The coordinator spawns a sub-agent by calling the **Task** tool.

Config rules (exam will nitpick spelling):

- tools list: `"type": "task"` (lowercase), `"name": "Task"` (capital T — exact)
- `allowedTools` **must** include `"Task"` or the coordinator cannot spawn anyone

Without Task in allowed tools → no delegation. Period.

## Agent definition (Task payload — 4 fields)
When the coordinator calls Task, it passes a strict **agent definition**:

1. **description** — label / role (“Web Search Specialist”)
2. **prompt** — goal, criteria, and any context the spoke needs
3. **allowedTools** — tools *this* worker may use (isolated list)
4. **model** — which model that spoke runs

Standard workers must **not** get Task (no recursive spawn). Only a designed sub-coordinator in a hierarchy gets Task.

## Parallel vs sequential (exam diagnostic)
To run in parallel: emit **multiple Task `tool_use` blocks in one coordinator response** — same `content` array, not separate turns.

- Parallel time = `max(S1, S2, S3)`
- Sequential time = `S1 + S2 + S3`

If the system is ~3× slower than expected → coordinator is spawning **one Task per turn** (sequential anti-pattern). Check the payload.

## Context isolation (the gotcha)
Sub-agents always start with a **blank** context.

They do **not** inherit the coordinator’s history, other spokes’ results, or any shared memory.

Need them to know something? The coordinator must **inject it into the prompt** of that Task call.

If a spoke returns irrelevant / duplicate / context-blind output → **missing explicit context injection** (not a “dumb” sub-agent).

## Prompt the goal, not the steps
Good: goal + quality criteria + guardrails (“find 5–8 peer-reviewed papers, flag conflicts, return JSON”).

Anti-pattern: step-by-step procedure (“go to Google Scholar, then write a report”). If that path breaks, the spoke cannot adapt.

## Cheat sheet
- all comm through coordinator (observability + errors)
- coordinator needs Task; standard sub-agents do not
- Task name = `"Task"`; allowedTools must list it
- agent definition = description, prompt, allowedTools, model
- parallel = many Task calls in **one** response
- blank context → inject into prompt
- slow system → sequential spawn anti-pattern
- siloed output → overly narrow decomposition
