---
name: summarize-notes
description: >
  Summarize and synthesize multiple research notes into a coherent overview.
  Use when the user asks to "summarize my notes", "what have I learned about X",
  "consolidate my research", "give me an overview of my notes on Y", or
  "what do I know about Z". Does NOT conduct new research — only synthesizes
  what already exists in the knowledge base.
---

# Skill: Summarize Notes

## What This Skill Does

Aggregates multiple notes into a coherent summary and saves it as a new
synthesized note. The key design principle here — and the reason this is
a skill rather than just a tool — is **incremental reading**.

A naive approach would be to read all notes at once and summarize. That works
for 3 notes but breaks for 30: you flood the context window with raw text,
leaving no room for the actual reasoning. This skill reads notes one at a time,
building a running synthesis as it goes.

---

## Phases

### Phase 1: Discover Scope

1. Call `get_current_date()` — for frontmatter stamping.
2. Call `list_notes()` to see what's available.
   - If a topic was specified, call `list_notes(tag_filter="{topic}")` first.
   - If no notes exist at all: stop and tell the user
     _"No notes found. Use the research-topic skill to create some first."_
3. Report to the user: "I found N notes. I'll summarize: [list titles]."

---

### Phase 2: Incremental Read and Synthesize

**Read one note at a time.** Do NOT call multiple `read_note()` calls at once.

For each note:
1. Call `read_note(title)`.
2. Extract: key claims, key themes, open questions.
3. Add to your running synthesis — update the mental model before reading the next note.

This incremental approach is the smallest-divisible-unit principle in action:
process one unit, update state, move to the next. It scales to any number of notes
without ever overloading the context window.

---

### Phase 3: Confirm Outline ← HITL CHECKPOINT

Before writing the final summary note, present the proposed outline to the user:

_"Here's what I'm planning to write:_
_**Summary: {topic}**_
_Sections: [Section 1], [Section 2], [Section 3]_
_Does this structure work, or should I reorganize?"_

Only write the note after confirmation.

---

### Phase 4: Write Summary Note

Call `write_note()` with:

- **Title:** `Summary: {topic or "All Notes"}`
- **Tags:** `["summary", "synthesized", "{topic-slug-if-any}"]`
- **Content:** Use the template below

---

## Note Template

```markdown
# Summary: {topic}

**Date:** {result from get_current_date()}
**Source Notes:** {comma-separated list of notes that were read}

## Overview

[2-3 sentence high-level synthesis]

## Key Themes

### Theme 1: {name}
[Summary of this theme across notes]

### Theme 2: {name}
[Summary of this theme across notes]

## Recurring Open Questions

[Questions that appear across multiple notes — these are the research frontiers]

## Contradictions or Tensions

[Places where notes disagree or where evidence is mixed]
```

---

## Telemetry

Add to frontmatter:
```yaml
skill_invoked: summarize-notes
notes_read: {N}
hitl_confirmed: true
```
