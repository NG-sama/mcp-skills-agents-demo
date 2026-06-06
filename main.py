"""
mcp-skills-agents-demo

This repo is a 101 companion for the article:
  "MCP, Skills & Agents — Path towards AI Digital Twins"

It is organized into three layers that mirror the article's building metaphors:

  Layer 1 — MCP Tools  (01_mcp/server.py)       ← the raw materials
  Layer 2 — Skills     (02_skills/*.md)           ← the architectural plans
  Layer 3 — Agent      (CLAUDE.md)                ← the zoning bylaws

To start the MCP server (Layer 1):
    uv run python 01_mcp/server.py

To use the full agent, open this repo in Claude Code.
The .claude/settings.json file will auto-connect the MCP server.
"""


def main():
    print("mcp-skills-agents-demo")
    print()
    print("Layers:")
    print("  01_mcp/server.py   — MCP tools (raw materials)")
    print("  02_skills/*.md     — Agent skills (architectural plans)")
    print("  CLAUDE.md          — Agent instructions (zoning bylaws)")
    print()
    print("Start the MCP server: uv run python 01_mcp/server.py")


if __name__ == "__main__":
    main()
