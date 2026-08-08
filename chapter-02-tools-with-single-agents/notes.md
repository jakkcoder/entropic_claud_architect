# chapter-02-tools-with-single-agents

Exam focus: agentic loops + stop reasons

## Stop reasons (will be on the exam)
Claude pauses and gives a `stop_reason`. Only two matter here:

- **`tool_use`** → Claude wants a tool. Your code runs the tool, sends the result back, and the loop continues.
- **`end_turn`** → Claude is done. Take the text answer and stop the loop.

Always decide “continue or stop” using `stop_reason` — not by reading Claude’s words.

## Roles
Each message needs a role:

- **system** → “who you are” instructions (set once)
- **user** → what the human asks, and also tool results you send back
- **assistant** → what Claude says, including tool requests

## Agentic loop (simple picture)
Chat: user asks → Claude answers → done.

Agent loop: user asks → Claude thinks → maybe uses a tool → looks at result → thinks again → repeats until `end_turn`.

- LLM = brain (decides which tool)
- Tools = hands (your code actually runs them)

Claude does **not** run your function. It only asks for a tool. You run it and return the result.

## Messages array (API is stateless)
Claude forgets past calls. Every API call must send the **full** history.

Typical order after a tool call:

1. `user` — question  
2. `assistant` — tool request (`tool_use`)  
3. `user` — tool result (`tool_result`)  
4. `assistant` — final answer (`end_turn`)

Rules:
- Append **assistant** first, then **user** (for the tool result)
- `tool_use_id` must match the tool call id
- Send tools list so Claude knows what it can use

## Tool definition (3 required fields)
1. **name** — tool name Claude calls  
2. **description** — when Claude should pick it  
3. **input_schema** — what inputs the tool needs  

Tool choice must be **model-driven** (via `stop_reason`). Do not hardcode a fixed step list or if/else like “tool done → stop”.

## Anti-patterns (exam will ask these)
Do **not** end the loop by:

1. Parsing Claude’s text (“I have completed…”) — wording changes; tool turns may have no text  
2. Using max iterations as the main stop rule — iterations are only a safety backup  
3. Checking content type (text / JSON / boolean) instead of `stop_reason`

## Cheat sheet
- `end_turn` = only valid main loop exit  
- `tool_use` = run tool and continue  
- assistant first, then user with tool result  
- match `tool_use_id`  
- send full history every time  
- avoid the 3 anti-patterns above  
