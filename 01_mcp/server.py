"""
ARCHITECTURE LAYER 1: MCP Tools — The Raw Materials
=====================================================
Metaphor: bricks, cement, wood.

Each tool here is a single, discrete capability. Tools have no opinion about
HOW they are combined — that's the Skills layer's job. They just do one thing
reliably and return a plain string result.

MCP Architecture Flow (for each tool call):
    User Prompt
        ↓
    LLM decides which tool is needed
        ↓
    MCP Client (Claude Code) sends JSON-RPC request
        ↓
    This server receives it via stdio pipe and executes the tool
        ↓
    Result string returned to the MCP Client
        ↓
    LLM continues reasoning with the result in context

Transport: stdio — Claude Code spawns this as a subprocess. Communication
happens over stdin/stdout as JSON-RPC messages. No network port is opened.

Run standalone (for manual testing):
    uv run python 01_mcp/server.py
    # The server blocks, waiting for JSON-RPC input. Ctrl+C to exit.
"""

import re
from datetime import datetime, timezone
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# Notes are stored as markdown files with YAML frontmatter.
# Path is resolved relative to this file, not the cwd — so the server
# works correctly regardless of where it is launched from.
NOTES_DIR = Path(__file__).parent / "notes"
NOTES_DIR.mkdir(exist_ok=True)

# The FastMCP instance is the server. The `name` appears in Claude Code's
# MCP panel. `instructions` gives the LLM a short description of what
# this server is for — it shows up alongside the tool list.
mcp = FastMCP(
    name="research-assistant",
    instructions=(
        "Tools for a personal research knowledge base. "
        "Notes are stored as markdown files with YAML frontmatter in 01_mcp/notes/. "
        "All tools return plain strings — errors are descriptive strings, not exceptions."
    ),
)


# ---------------------------------------------------------------------------
# Internal helpers (not MCP tools — private to this module)
# ---------------------------------------------------------------------------

def _title_to_slug(title: str) -> str:
    """Convert a title to a safe filename slug."""
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    """
    Parse YAML frontmatter from a markdown string without a YAML library.
    Returns (frontmatter_dict, body_text).
    Only handles simple key: value and key: [list] patterns.
    """
    if not text.startswith("---"):
        return {}, text

    end = text.find("\n---", 3)
    if end == -1:
        return {}, text

    fm_block = text[3:end].strip()
    body = text[end + 4:].lstrip("\n")
    fm: dict = {}

    for line in fm_block.splitlines():
        if ":" not in line:
            continue
        key, _, raw_value = line.partition(":")
        key = key.strip()
        raw_value = raw_value.strip()

        # Handle inline list: [tag1, tag2]
        if raw_value.startswith("[") and raw_value.endswith("]"):
            items = [i.strip().strip('"').strip("'") for i in raw_value[1:-1].split(",")]
            fm[key] = [i for i in items if i]
        else:
            fm[key] = raw_value.strip('"').strip("'")

    return fm, body


def _build_frontmatter(title: str, tags: list[str], created_at: str) -> str:
    tags_str = "[" + ", ".join(tags) + "]"
    return f"---\ntitle: {title}\ntags: {tags_str}\ncreated_at: {created_at}\n---\n\n"


# ---------------------------------------------------------------------------
# MCP Tools — the "bricks, cement, wood"
# ---------------------------------------------------------------------------

@mcp.tool()
def write_note(title: str, content: str, tags: list[str] | None = None) -> str:
    """
    Write a research note to the knowledge base.

    Creates or overwrites a markdown file with YAML frontmatter containing
    title, tags, and creation timestamp.

    This is the foundational persistence tool — the "cement" that holds
    research together. All other tools read what this tool writes.

    Args:
        title: Human-readable title. Also used to derive the filename slug.
        content: Markdown body content for the note.
        tags: Optional list of tag strings for categorization and filtering.

    Returns:
        The file path of the written note, or an error string.
    """
    tags = tags or []
    slug = _title_to_slug(title)
    file_path = NOTES_DIR / f"{slug}.md"

    # Collision guard: if a file with this slug exists but has a different
    # title in its frontmatter, warn rather than silently overwrite.
    if file_path.exists():
        existing_fm, _ = _parse_frontmatter(file_path.read_text(encoding="utf-8"))
        existing_title = existing_fm.get("title", "")
        if existing_title and existing_title.lower() != title.lower():
            return (
                f"Warning: slug '{slug}' is already used by note '{existing_title}'. "
                f"Choose a different title, or explicitly confirm overwrite by "
                f"passing the exact existing title."
            )

    created_at = datetime.now(timezone.utc).isoformat()
    frontmatter = _build_frontmatter(title, tags, created_at)
    file_path.write_text(frontmatter + content, encoding="utf-8")
    return f"Note written: {file_path}"


@mcp.tool()
def read_note(title: str) -> str:
    """
    Read a note from the knowledge base by title.

    Performs a case-insensitive slug match — you don't need the exact title,
    just something that slugifies to the same value (e.g. "AI Safety" and
    "ai safety" both match "ai-safety.md").

    Returns the full file content including YAML frontmatter, or a descriptive
    error string if no match is found.

    Args:
        title: The title of the note to read.
    """
    slug = _title_to_slug(title)
    file_path = NOTES_DIR / f"{slug}.md"

    if not file_path.exists():
        available = [f.stem for f in NOTES_DIR.glob("*.md")]
        hint = f" Available notes: {available}" if available else " No notes exist yet."
        return f"Note not found: '{title}' (slug: '{slug}').{hint}"

    return file_path.read_text(encoding="utf-8")


@mcp.tool()
def list_notes(tag_filter: str | None = None) -> str:
    """
    List all notes in the knowledge base.

    Parses YAML frontmatter from each note file to extract title, tags, and
    creation date. Optionally filter by tag — returns only notes that include
    that tag in their frontmatter.

    This is typically the first tool called in any skill — it lets the agent
    understand what raw material already exists before deciding what to do.

    Args:
        tag_filter: If provided, only return notes that include this tag.

    Returns:
        A formatted string listing matching notes, or a message if none found.
    """
    note_files = sorted(NOTES_DIR.glob("*.md"))

    if not note_files:
        return "No notes found. Use write_note() to create your first note."

    results = []
    for note_file in note_files:
        text = note_file.read_text(encoding="utf-8")
        fm, _ = _parse_frontmatter(text)
        note_title = fm.get("title", note_file.stem)
        note_tags = fm.get("tags", [])
        created_at = fm.get("created_at", "unknown date")

        # Apply tag filter if requested
        if tag_filter and tag_filter not in note_tags:
            continue

        tags_display = ", ".join(note_tags) if note_tags else "no tags"
        date_display = created_at[:10] if len(created_at) >= 10 else created_at
        results.append(f"  • {note_title}  [tags: {tags_display}]  — {date_display}")

    if not results:
        return f"No notes found with tag '{tag_filter}'."

    header = f"Research Notes ({len(results)} found"
    if tag_filter:
        header += f", filtered by tag: '{tag_filter}'"
    header += "):"

    return header + "\n" + "\n".join(results)


@mcp.tool()
def search_notes(query: str) -> str:
    """
    Full-text search across all notes in the knowledge base.

    Searches both the YAML frontmatter and the markdown body for the query
    string (case-insensitive substring match). Returns matching note titles
    and the specific lines that matched — giving enough context to decide
    which notes are worth reading in full.

    Prefer this over read_note() when you don't know which notes are relevant.
    It keeps context window usage low by returning only matched excerpts rather
    than full note contents.

    Args:
        query: Search string (case-insensitive substring match).

    Returns:
        Matching notes with matched lines, or a message if nothing found.
    """
    note_files = sorted(NOTES_DIR.glob("*.md"))

    if not note_files:
        return "No notes found to search."

    results = []
    query_lower = query.lower()

    for note_file in note_files:
        text = note_file.read_text(encoding="utf-8")
        fm, _ = _parse_frontmatter(text)
        note_title = fm.get("title", note_file.stem)

        matched_lines = []
        for i, line in enumerate(text.splitlines(), start=1):
            if query_lower in line.lower():
                matched_lines.append(f"    line {i}: {line.strip()}")

        if matched_lines:
            results.append(f"  [{note_title}]")
            results.extend(matched_lines[:5])  # cap at 5 matches per note
            if len(matched_lines) > 5:
                results.append(f"    ... and {len(matched_lines) - 5} more matches")

    if not results:
        return f"No matches found for '{query}'."

    return f"Search results for '{query}':\n" + "\n".join(results)


@mcp.tool()
def get_current_date() -> str:
    """
    Return the current UTC date and time in ISO 8601 format.

    Use this tool whenever you need to:
    - Stamp a note with a creation date
    - Reason about when information was captured
    - Check if research notes are recent enough to be relevant

    Do NOT use your training knowledge to infer the current date — always
    call this tool. Training data has a cutoff; this tool does not.

    Returns:
        Current UTC datetime as an ISO 8601 string, e.g. "2026-06-06T14:32:00+00:00"
    """
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Transport: stdio
    # Claude Code (or any MCP client) spawns this script as a subprocess.
    # It sends JSON-RPC requests on stdin and reads responses on stdout.
    # This process blocks until the client closes the connection.
    mcp.run(transport="stdio")
