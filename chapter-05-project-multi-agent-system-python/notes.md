# chapter-05-project-multi-agent-system-python

Exam focus: putting Ep 01–03 together — coordinator + structured findings + per-subagent loops
Code: `capstone-project.py` (refund case)

This capstone is not a new pattern. It is the first three lessons in one system:

| Lesson | Concept used here |
|---|---|
| Ep 01 | Each sub-agent runs its **own agentic loop** (`stop_reason` until `end_turn`) |
| Ep 02 | Coordinator **decomposes → delegates → aggregates** |
| Ep 03 | Coordinator injects a **structured finding** into the next sub-agent’s prompt |

## Scenario
Customer `C001` wants a refund for order `O100`.

Coordinator flow:

1. Spawn **Customer Verifier** — does the customer exist?
2. Pass that finding forward as a **typed object**, not a prose summary
3. Spawn **Refund Processor** — lookup order, confirm ownership, refund if eligible
4. **Aggregate** both findings into one case summary

## Coordinator pattern (Ep 02)
Coordinator does the four jobs from lesson 2:

1. **Decompose** — verify customer, then process refund
2. **Delegate** — spawn a specialist per subtask, with a **scoped tool list**
3. **Aggregate** — combine verification + refund into the final summary
4. **Stop on failure** — if verification fails, do not spawn the refund agent

Tool isolation in this project:

- Verifier gets **only** `get_customer`
- Processor gets **only** `lookup_order` + `process_refund`

A sub-agent is not a different kind of thing. It is another agentic loop with a narrower role, prompt, and tool list. The coordinator spawned it — that is the only reason it is called a “sub-agent.”

## Structured context passing (Ep 03) — the exam lever
Sub-agents start blank. They do not inherit coordinator history.

Bad: `"Here's what the last agent found…"` as free-form text.

Good: a **typed dict** with explicit fields, then `json.dumps` into the next prompt:

```
{
  "subagent_role": "Customer Verifier",
  "task": "...",
  "result": "...",
  "status": "complete"
}
```

Exam diagnostic: if verification fails (`C99` does not exist) and the refund sub-agent **still runs**, you get hallucinated refunds. Gate the second spawn on the structured finding. Unstructured context is what lets the second agent invent results.

Demo: `C001` + `O100` → verified (Alice) → refund processed. `C99` → verifier returns “does not exist” → case closes; processor never starts.

## Agentic loop (Ep 01) — same loop, every sub-agent
Until `stop_reason == "end_turn"`:

- `tool_use` → append **full assistant message first** → run tools → append `tool_result` as user → send history back
- `end_turn` → take final text, return the finding, exit

Do not stop by parsing prose. Same three anti-patterns as lesson 1.

## Tools + registry (not new — just reused)
Schema is what Claude sees: `name`, `description`, `input_schema`.

This project’s tools:

- `get_customer` — required `customer_id`
- `lookup_order` — required `order_id`
- `process_refund` — issue refund after ownership is confirmed

Your code owns execution. `TOOL_REGISTRY` maps name → Python function. Claude never runs the function.

## Exam trap: Task tool is **not** in this Python file
Architecturally this **is** coordinator + sub-agents. Implementation-wise it is `run_subagent()` — a normal function call.

The **Task** tool (`"type": "task"`, `"name": "Task"`) is a **Claude Code / Agent SDK** feature. It is **not** in the raw Anthropic Python SDK.

Exam cares about the **pattern**, not whether the spawn is a Task `tool_use` or a Python function:

- coordinator decomposes
- each worker gets a scoped prompt + scoped tools
- findings are structured objects injected into the next prompt
- each worker loops on `stop_reason`
- failed verification must block the next spawn

If a scenario asks “how does the coordinator spawn sub-agents in Claude Code / Agent SDK?” → **Task tool**. If it asks “what pattern is this Python capstone showing?” → same architecture, **without** Task.

## Cheat sheet
- capstone = Ep01 loop + Ep02 coordinator + Ep03 structured findings
- sub-agent = same loop, narrower role/tools
- pass a typed finding object, not prose
- failed verify → do **not** spawn refund (stops hallucination)
- scoped tools per role
- Task tool = Claude Code / Agent SDK only; raw Python SDK uses function calls
- exam tests the pattern, not the spawn mechanism
