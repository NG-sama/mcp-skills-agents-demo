---
name: create-briefing
description: >
  Transform research notes into a polished, audience-ready briefing document.
  Use when the user asks to "write a briefing", "create a report for [audience]",
  "prepare a summary for [audience]", or "format my research for [audience]".
  IMPORTANT: This skill does NOT conduct new research. It requires notes to
  already exist in the knowledge base. If no notes exist, refuse and direct
  the user to the research-topic skill first.
---

# Skill: Create Briefing

## What This Skill Does

Transforms raw research notes into a polished document calibrated for a
specific audience. This is the "last mile" skill — it handles formatting
and audience-calibration only, not research itself.

This embodies the smallest-divisible-unit principle: each skill does exactly
one thing. `research-topic` generates raw material. `summarize-notes` consolidates
it. This skill formats it for delivery. Each skill is independently valuable and
can be invoked without the others.

---

## Phases

### Phase 1: Precondition Check

Before doing anything else:

1. Call `list_notes()`.
2. If no notes exist: **STOP**. Tell the user:
   _"There are no notes in the knowledge base to brief from. Please use the
   research-topic skill to generate some research first, then come back here."_
   Do not proceed. Do not generate a briefing from training data alone.
3. If notes exist: report what's available and confirm they cover the briefing topic.

---

### Phase 2: Audience Calibration ← HITL CHECKPOINT #1

Ask the user before doing any writing:

_"Who is this briefing for? (e.g., technical team, executive leadership,
external partner, personal reference?) This determines the depth, vocabulary,
and length of the document."_

Wait for the answer. Do not assume an audience.

---

### Phase 3: Read Relevant Notes

Based on the topic and audience:

1. Call `search_notes(query="{topic}")` to find relevant notes.
2. Call `read_note()` for each relevant note — one at a time (same incremental
   principle as the summarize-notes skill: no bulk reads).
3. Identify what to include vs. what is too detailed for this audience.

---

### Phase 4: Confirm Outline ← HITL CHECKPOINT #2

Present the proposed briefing structure before writing:

_"Here's the outline I'm planning for the {audience} briefing:_
_1. Executive Summary (2-3 sentences)_
_2. Background_
_3. Key Findings_
_4. Recommendations_
_Does this work, or should I adjust the structure or scope?"_

Only proceed after confirmation.

---

### Phase 5: Write the Briefing

Call `write_note()` with:

- **Title:** `Briefing: {topic} — {audience}`
- **Tags:** `["briefing", "{audience-slug}", "{topic-slug}"]`
- **Content:** Use the template below, calibrated for the confirmed audience

---

## Briefing Template

```markdown
# Briefing: {topic}

**Prepared for:** {audience}
**Date:** {result from get_current_date()}
**Source Notes:** {list of notes used}

---

## Executive Summary

[2-4 sentences. What does this audience need to know? Start with the conclusion.]

## Background

[Context: why does this topic matter? What prompted the research?]

## Key Findings

1. **Finding:** [Statement] — *Confidence: High/Medium/Low*
2. **Finding:** [Statement] — *Confidence: High/Medium/Low*

## Recommendations

- [Action 1]
- [Action 2]

## Open Questions

[What do we still not know? What would change the conclusions?]

---
*Note: This briefing was synthesized from research notes. See source notes
for full citations and raw findings.*
```

---

## Audience Calibration Guide

| Audience | Tone | Length | Technical depth |
|---|---|---|---|
| Executive / leadership | Assertive, outcome-focused | Short (1 page) | Minimal |
| Technical team | Precise, evidence-cited | Medium (2-3 pages) | Full |
| External partner | Formal, context-heavy | Medium | Selective |
| Personal reference | Informal, complete | As needed | Full |

---

## Telemetry

Add to frontmatter:
```yaml
skill_invoked: create-briefing
audience: "{audience}"
notes_read: {N}
hitl_checkpoints_confirmed: 2
```
