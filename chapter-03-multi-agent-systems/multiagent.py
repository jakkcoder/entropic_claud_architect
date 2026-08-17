cordinator_config = {
     "model":"us.anthropic.claude-haiku-4-5-20251001-v1:0",
     "System_prompt":"""You are a helpful assistant that can coordinate multiple agents to 
     complete a task.""",
     "tools": [
        {
            "type":"task",
            "name":"Task",
        },
     ],
     "allowed_tools": [
        "Task","compile_report"
     ],
}


task_tool_call = {
    "type": "tool_use",
    "id": "tu_web_search_001",
    "name": "Task",
    "input": {
        # --- AgentDefinition fields ---
        "description": "Web Search Specialist",  # label
        "prompt": """Research goal: Find 5-8 recent papers (2022-2025)
on offshore wind energy environmental impact in the EU.
Quality criteria: peer-reviewed, include key findings,
flag conflicting conclusions. Return as structured JSON.""",
        # --- Subagent scoped to its role - NO Task tool here ---
        "tools": ["WebSearch", "WebFetch"],
        "model": "us.anthropic.claude-haiku-4-5-20251001-v1:0",
    },
}

coordinator_response = {
    "role": "assistant",
    "content": [
        {"type": "text", "text": "Researching in parallel across 3 domains."},

        # --- Task 1 ---
        {
            "type": "tool_use",
            "id": "tu_env",
            "name": "Task",
            "input": {
                "description": "Environmental Researcher",
                "prompt": """Research goal: Find 5-8 recent papers (2022-2025)
on offshore wind energy environmental impact in the EU.
Quality criteria: peer-reviewed, include key findings,
flag conflicting conclusions. Return as structured JSON.""",
                "tools": ["WebSearch", "WebFetch"],
            },
        },

        # --- Task 2 ---
        {
            "type": "tool_use",
            "id": "tu_econ",
            "name": "Task",
            "input": {
                "description": "Economic Data Researcher",
                "prompt": """Research goal: Find 5-8 recent sources (2022-2025)
on offshore wind energy economics in the EU (LCOE, subsidies,
jobs, grid costs). Quality criteria: cite sources, include
key figures, flag conflicting estimates. Return as structured JSON.""",
                "tools": ["WebSearch", "WebFetch"],
            },
        },

        # --- Task 3 ---
        {
            "type": "tool_use",
            "id": "tu_policy",
            "name": "Task",
            "input": {
                "description": "EU Policy Analyst",
                "prompt": """Research goal: Find 5-8 recent sources (2022-2025)
on EU offshore wind policy (REPowerEU, permitting, maritime
spatial planning). Quality criteria: cite official/legal
sources, note conflicts across member states. Return as structured JSON.""",
                "tools": ["WebSearch", "WebFetch"],
            },
        },
    ]
}
# ↑ ALL THREE in the same content array = PARALLEL execution
