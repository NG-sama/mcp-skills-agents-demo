---
name: research-topic
description: >
  Deep-dive research on a topic using the research-assistant MCP tools.
  Use when the user asks to "research", "investigate", "learn about",
  "deep dive", or "look into" a topic. Produces a structured note with
  key findings, open questions, and a telemetry frontmatter entry.
  Do NOT invoke for casual one-line questions — this is for sustained inquiry.
---

# Skill: Research Topic

## What This Skill Does

Runs a structured, reproducible research session and stores the findings as
a note. This is the "architectural plan" for research — it tells you HOW to
combine the MCP tools together in the right order to accomplish the goal.

Without this skill, the agent would have to reason out the process from scratch
each time, wasting context window tokens on procedural decisions. By encoding
the procedure here, that prime real estate is freed for actual content.

---

## Phases

### Phase 1: Context Audit (always run first, no user confirmation needed)

Check what already exists before doing any new work.

1. Call `get_current_date()` — record the date for frontmatter stamping.
2. Call `list_notes()` — get a full inventory of the knowledge base.
3. Call `search_notes(query="{topic}")` — find existing notes that may be relevant.
4. Report to the user:
   - What notes already exist on this topic
   - What gaps remain (what's NOT in the knowledge base yet)
   - Your proposed research plan for Phase 2

---

### Phase 2: Research ← HITL CHECKPOINT

**STOP HERE. Present your Phase 1 findings and proposed plan to the user.**
Ask: _"I found [X existing notes]. My plan for this research session is [Y].
Does this scope look right before I proceed?"_

This is the Human-in-the-Loop checkpoint. Confirming scope before executing
prevents wasted work and ensures the output matches what the user actually needs.

Only proceed to Phase 2 after the user confirms.

**Phase 2 steps (after confirmation):**

1. If relevant notes exist: call `read_note()` for each relevant one — read
   them one at a time, not all at once. This is intentional: loading all notes
   simultaneously bloats the context window unnecessarily.
2. Synthesize what you know from existing notes + your own knowledge.
3. Identify the key themes, controversies, and open questions.
4. Do NOT invent sources. If a claim comes from your training data, note it as:
   `Source: model training data (verify independently)`.

---

### Phase 3: Store Findings

Write a structured note using `write_note()`:

- **Title:** `Research: {topic}`
- **Tags:** `["research", "{topic-slug}", "synthesized"]`
- **Content:** Use the template below

---

## Note Template

```markdown
# Research: {topic}

**Date:** {result from get_current_date()}
**Status:** Draft

## Key Findings

- Finding 1 (Source: ...)
- Finding 2 (Source: ...)

## Open Questions

- Question 1
- Question 2

## Related Notes

- Links to any existing notes that informed this research

## Sources & References

- Source 1
- Source 2
```

---

## Telemetry

Add this block to the note's YAML frontmatter to track skill usage:

```yaml
skill_invoked: research-topic
phases_completed: 3
hitl_confirmed: true
```

This creates a lightweight audit trail. Over time, reviewing which notes have
`phases_completed: 1` vs `3` reveals where research sessions tend to drop off —
useful for improving both the skill and the agent's instructions.
