"""changelog_agent.py: a small Agent SDK script that drafts a changelog entry.

The script runs `git log` itself and passes the output to the agent, so the
agent never needs shell access. It may read files and write CHANGELOG.md.

Setup (see step 8.5):
    python3 -m venv .venv && source .venv/bin/activate
    pip install claude-agent-sdk
    export ANTHROPIC_API_KEY=<your-api-key>    # API billing, not your Pro plan

Run from your project root:
    python changelog_agent.py v1.2.0
"""

import asyncio
import subprocess
import sys

from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, query


def commits_since(tag: str) -> str:
    result = subprocess.run(
        ["git", "log", "--oneline", f"{tag}..HEAD"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


async def main(tag: str) -> None:
    commits = commits_since(tag)
    if not commits:
        print(f"No commits since {tag}. Nothing to do.")
        return

    prompt = f"""Add a new entry at the top of CHANGELOG.md for the changes since {tag}.
Create the file if it doesn't exist.

Commits since {tag}:
{commits}

Rules:
- Group the changes under "Added", "Changed" and "Fixed".
- One plain-English line per user-visible change. Skip refactors, tests and CI.
- Don't edit any file other than CHANGELOG.md. Don't run commands.
- When you're done, reply with exactly OK on the last line."""

    async for message in query(
        prompt=prompt,
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Glob"],  # pre-approve reading
            permission_mode="acceptEdits",  # auto-approve file edits
        ),
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print(block.text)
                elif hasattr(block, "name"):
                    print(f"Tool: {block.name}")
        elif isinstance(message, ResultMessage):
            print(f"Done: {message.subtype}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python changelog_agent.py <since-tag>")
    asyncio.run(main(sys.argv[1]))
