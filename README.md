# MCP, Skills & Agents — 101 Demo Repo

Companion repository for the article:
**"MCP, Skills & Agents — Path towards AI Digital Twins"**

This repo demonstrates how MCP tools, Agent Skills, and Agent Instructions
compose into a focused AI assistant — the foundation of an AI digital twin.

---

## The Three-Layer Model

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER PROMPT                                   │
│              "Research AI safety for me"                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 3 — Agent Instructions  (CLAUDE.md)                      │
│  The Zoning Bylaws                                               │
│                                                                  │
│  "You are a research assistant. Use the research-topic skill.    │
│   Always confirm scope before executing. Cite your sources."     │
└────────────────────────┬────────────────────────────────────────┘
                         │ routes to skill
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 2 — Agent Skills  (02_skills/research_topic.md)          │
│  The Architectural Plans                                         │
│                                                                  │
│  Phase 1: audit existing notes  →  HITL checkpoint              │
│  Phase 2: research & synthesize  →  write structured note        │
└────────────────────────┬────────────────────────────────────────┘
                         │ calls tools
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 1 — MCP Tools  (01_mcp/server.py)                        │
│  The Raw Materials                                               │
│                                                                  │
│  list_notes()  search_notes()  read_note()                       │
│  write_note()  get_current_date()                                │
└─────────────────────────────────────────────────────────────────┘
```

| Layer | Building Metaphor | Files | Role |
|---|---|---|---|
| MCP Tools | Bricks, cement, wood | `01_mcp/server.py` | Raw discrete capabilities |
| Skills | Architectural plans | `02_skills/*.md` | HOW to combine the capabilities |
| Agent Instructions | Zoning bylaws | `CLAUDE.md` | WHAT the agent is and where it operates |

---

## One Request, End-to-End

Here's what happens when you type **"research Python async patterns"** in Claude Code:

```
1. CLAUDE.md is loaded → agent knows it's a research assistant with research-topic skill
2. "research" keyword → agent selects the research-topic skill
3. Skill Phase 1 runs:
      → get_current_date()          # MCP tool call
      → list_notes()                # MCP tool call
      → search_notes("async")       # MCP tool call
4. Agent reports: "I found 0 existing notes. My plan: research coroutines,
   event loops, asyncio. Shall I proceed?"
5. User says yes → HITL checkpoint cleared
6. Skill Phase 2 runs (synthesis from knowledge + existing notes)
7. Skill Phase 3 runs:
      → write_note(                 # MCP tool call
            title="Research: Python Async Patterns",
            content="...",
            tags=["research", "python", "async"]
        )
8. Note saved to 01_mcp/notes/research-python-async-patterns.md
```

Total MCP tool calls: 4. The skill orchestrated them. The agent instructions
made sure the HITL checkpoint happened. Each layer did exactly one job.

---

## Quickstart

### Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (package manager)

```bash
# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 1. Install dependencies

```bash
uv sync
```

### 2. Verify the MCP server starts

```bash
uv run python 01_mcp/server.py
# Server blocks waiting for JSON-RPC input via stdio. Ctrl+C to exit.
```

### 3. Open in Claude Code

```bash
claude
```

Claude Code will read `.claude/settings.json` and automatically connect to the
`research-assistant` MCP server. You should see the 5 tools listed in the MCP panel:
- `write_note`
- `read_note`
- `list_notes`
- `search_notes`
- `get_current_date`

The `CLAUDE.md` file configures the agent's identity and behavior.
The `02_skills/*.md` files are available as agent skills.

### 4. Try it

```
You: research the concept of "context window" in LLMs
You: summarize my notes
You: write a briefing on context windows for a non-technical executive
```

---

## Repository Structure

```
mcp-skills-agents-demo/
│
├── CLAUDE.md                          <- Layer 3: Agent instructions (zoning bylaws)
│
├── 01_mcp/
│   ├── server.py                      <- Layer 1: MCP server with 5 tools
│   └── notes/                         <- Runtime: where notes are stored
│
├── 02_skills/
│   ├── research_topic.md              <- Layer 2: Research SOP
│   ├── summarize_notes.md             <- Layer 2: Summarization SOP
│   └── create_briefing.md             <- Layer 2: Briefing SOP
│
├── 03_agents/
│   └── PERSONA.md                     <- Explanation: what CLAUDE.md does and why
│
├── .claude/
│   └── settings.json                  <- Registers the MCP server for Claude Code
│
├── main.py                            <- Entry point + architecture pointers
└── pyproject.toml                     <- Python project: mcp>=1.9.0, anyio>=4.0
```

---

## Key Concepts

### Why Skills prevent context window bloat

Without skills, the agent has to reason out its procedure on every request:
_"How do I research a topic? I should probably check what I already have,
then plan my research, then write it down..."_ — that reasoning takes tokens.

With a skill, the procedure is loaded on-demand as a document. The agent reads
the SOP and follows it. The context window is used for content, not procedure.

> Skills are SOPs for your agent. They free the context window for thinking,
> not for remembering how to think.

### Why HITL checkpoints matter

The pattern used in this repo: **Phase 1 is read-only, Phase 2 has side effects.**
The HITL checkpoint sits between them.

- Phase 1 is cheap: look at what exists, form a plan, report to user
- Phase 2 is expensive: write notes, call APIs, produce output

By confirming after Phase 1, you catch misaligned scope at zero cost — before
any irreversible work happens.

### Why the SDU (Smallest Divisible Unit) principle

Each skill does exactly one thing:
- `research-topic` generates raw research
- `summarize-notes` consolidates existing notes
- `create-briefing` formats notes for an audience

This means you can run just the briefing skill if notes already exist. Or run
research + summarize without briefing. Each skill is independently valuable,
debuggable, and measurable via telemetry.

---

## Security Considerations

When building MCP tools for real use, review:
- [WS4 Secure Design Patterns for Agentic Systems](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/blob/main/model-context-protocol-security.md)

Key principles relevant to this demo:
- **Least privilege**: the MCP server only reads/writes within `01_mcp/notes/`
- **No shell execution**: tools use Python stdlib only, no subprocess or os.system
- **Explicit paths**: `NOTES_DIR` is resolved from `__file__`, not from user input

---

## Article

This repo accompanies: _"MCP, Skills & Agents — Path towards AI Digital Twins"_

The article covers:
1. MCP architecture and security considerations
2. How SKILL.md files work and why they matter for context window management
3. Agent instructions as "zoning bylaws"
4. Strategic principles: HITL, smallest-divisible-unit design, telemetry/KPIs
