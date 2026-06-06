# Layer 3: Agent Persona — The Zoning Bylaws

## What This Directory Is

This directory is the explanatory companion to `CLAUDE.md` (in the repo root).
`CLAUDE.md` is the **functional** agent instructions file — it's what Claude Code
actually reads and uses to configure the agent's behavior. This file is for **you,
the reader** — to explain what `CLAUDE.md` does and why it's structured the way it is.

---

## The "Zoning Bylaws" Metaphor

In the article's building metaphor:

| Layer | Metaphor | File(s) | Role |
|---|---|---|---|
| MCP Tools | Bricks, cement, wood | `01_mcp/server.py` | Raw capabilities |
| Skills | Architectural plans | `02_skills/*.md` | How to combine capabilities |
| Agent Instructions | Zoning bylaws | `CLAUDE.md` | What can be built and where |

Zoning bylaws don't specify how to build a house — that's the architect's job.
They specify **what kind of structure is permitted on this land**: residential vs.
commercial, height limits, setback requirements, permitted uses.

`CLAUDE.md` works the same way. It doesn't tell the agent how to research a topic
(that's the skill's job). It tells the agent what kind of agent it is, what it's
allowed to do, and how to handle edge cases.

---

## What Makes a Good CLAUDE.md

A well-written `CLAUDE.md` answers four questions:

### 1. Identity — What am I?
Not just a name, but a capability map. The agent needs to know which tools and
skills are available to it so it can route requests correctly. See the "What I Am"
section in `../CLAUDE.md`.

### 2. Scope — What do I do and NOT do?
Explicit "What I Do NOT Do" sections are as important as the "What I Do" sections.
Without them, the agent will try to fulfill any request using whatever tools are
available — often producing low-quality results outside its intended domain.

### 3. Behavioral constraints — How do I behave?
These are the invariants that hold regardless of the specific task: always cite
sources, always read incrementally, always confirm before overwriting. These are
the load-bearing walls of the agent's behavior.

### 4. HITL policy — When do I pause?
The Human-in-the-Loop checkpoints. Explicit policies here prevent the agent from
running off and doing expensive work on a misunderstood task. They also create
natural opportunities for the user to steer.

---

## The HITL Design Philosophy

HITL is not just "ask the user more questions." It's a specific design pattern:

```
[Agent starts task]
    ↓
[Phase 1: gather context, no side effects]
    ↓
[HITL checkpoint: present findings + proposed plan]
    ↓ (user confirms)
[Phase 2: execute with side effects — write notes, call APIs, etc.]
```

The key insight: **Phase 1 is cheap (read-only), Phase 2 is expensive (write, irreversible)**.
The HITL checkpoint sits between cheap discovery and expensive execution.

This structure means:
- The user sees the agent's understanding before work begins
- Misalignments are caught early, at zero cost
- The agent never does expensive work on a wrong assumption

This is "small and modular design" applied to AI agents: each phase is independently
reviewable, testable, and interruptible.

---

## Smallest-Divisible-Unit Principle

Notice that each skill in `02_skills/` does exactly one thing:
- `research-topic` → generates raw research notes
- `summarize-notes` → consolidates existing notes
- `create-briefing` → formats notes for an audience

None of them do all three. This is the SDU principle: identify the smallest unit
of work that produces a standalone output, and make that the skill boundary.

Benefits:
- **Composability**: You can run just the briefing skill if notes already exist.
- **Debuggability**: When something goes wrong, you know which skill failed.
- **Context efficiency**: Each skill loads only what it needs into context.
- **Telemetry granularity**: You can measure which specific skill is most used.

---

## What "Digital Twin" Means in This Context

The article describes the goal as building "AI digital twins" — an agent that
mirrors a specific human's workflow and knowledge.

This three-layer architecture is the foundation:
- **MCP tools** mirror the human's tools (notes app, search, calendar)
- **Skills** mirror the human's procedures (how they research, how they brief)
- **CLAUDE.md** mirrors the human's role, constraints, and communication style

A digital twin isn't just a chatbot with access to your files. It's an agent
that knows your process, follows your conventions, and escalates to you at the
right decision points — not at every step, and not never.

The HITL checkpoints are where the "twin" and the "human" stay synchronized.
