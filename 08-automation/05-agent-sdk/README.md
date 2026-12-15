# 8.5 The Agent SDK

> **Phase 8 · Automation: scripts, schedules, CI and the Agent SDK** · Step 5 of 6
> **Status:** ✅ Written · **Level:** 🔴 Advanced · **Reading time:** ~14 min
> **Verified against docs on:** 2026-12-15

## TL;DR

- The **Claude Agent SDK** gives you *"the same tools, agent loop, and context management that power Claude Code, programmable in Python and TypeScript."* Packages: **`claude-agent-sdk`** (Python 3.10+) and **`@anthropic-ai/claude-agent-sdk`** (Node.js 18.14+).
- The core call is **`query(prompt, options)`**, an async iterator of messages: Claude's text, each tool call, and a final result. Options such as `allowed_tools` and `permission_mode` work like the CLI flags from [8.1](../01-headless-mode/README.md).
- **Billing:** use an **API key** (`ANTHROPIC_API_KEY` from the Claude Console), or Bedrock, Vertex or Foundry credentials. This is **API billing, separate from your Pro plan**. Third-party products may not offer claude.ai login unless Anthropic approved it.
- It's for **building your own tools and products** on Claude Code's engine. For your own daily work, the CLI is simpler; for a one-off script, `claude -p` is often enough.
- **Deploy agents like untrusted code:** run them in an isolated environment (sandbox, container or VM), give them only the files and network they need, and keep credentials **outside** the agent behind a proxy.

## What it is

In plain words: everything Claude Code does (reading files, running commands, editing code, using subagents and MCP) is available as a library you call from your own program. You write the program around it: where the prompt comes from, which tools it may use, what to do with the result.

The docs compare the options:

| You want to | Use |
| --- | --- |
| Embed Claude Code's agent in your own Python or TypeScript application | **Agent SDK** |
| Interactive development or one-off tasks in a terminal | **Claude Code CLI** |
| Call the Claude API directly and write the tool loop yourself | **Client SDK** (Messages API) |
| Have Anthropic host the agent | **Managed Agents** |

And for other languages: *"run the CLI as a subprocess with the `-p` flag and `--output-format json`."*

What you get, from the overview: built-in tools, hooks, subagents, MCP, permissions, sessions, and *"Skills, commands, and memory: Load automatically from your project's `.claude/` and from `~/.claude/`, same as Claude Code"*. Everything from Phases 2 and 6 works in your agent too.

Terms:

- **Agent:** *"an application that completes a task by planning its own steps and calling tools that read files, run commands, or edit code."*
- **Message stream:** the sequence of messages `query` yields: assistant messages (text and tool calls) and a final result message.

## Why it matters

`claude -p` covers a lot, but some jobs need a real program around the agent:

- A **changelog writer** that collects commits itself, asks Claude to write the entry, then posts it to Slack.
- An **internal support bot** that reads your docs and code to answer questions, with tools you define.
- A **migration service** that runs on a server, processes repositories from a queue, and records each result in a database.

Doing these with shell scripts gets messy fast: parsing JSON from stdout, handling errors, keeping sessions. The SDK gives you typed messages, options and callbacks in a language you already use.

## How it works

```mermaid
flowchart LR
    P[Your program] -->|"query(prompt, options)"| SDK[Agent SDK<br/>bundles the Claude Code binary]
    SDK -->|agent loop: tools, context| API[(Claude API<br/>your API key)]
    SDK -->|messages: text, tool calls, result| P
    SDK -->|Read, Edit, Bash...| FS[Files in the working folder]
```

### Install

Python (pip):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install claude-agent-sdk
```

TypeScript:

```bash
npm init -y
npm pkg set type=module
npm install @anthropic-ai/claude-agent-sdk
npm install --save-dev tsx
```

Both SDKs **bundle a native Claude Code binary**, so most installs don't need Claude Code installed separately.

### Authenticate

```bash
export ANTHROPIC_API_KEY=<your-api-key>
```

- Get the key from the Claude Console (platform.claude.com). Usage is billed to that account.
- The SDK reads the key from the environment. It **doesn't load `.env` files** on its own.
- Cloud providers instead: `CLAUDE_CODE_USE_BEDROCK=1`, `CLAUDE_CODE_USE_VERTEX=1` or `CLAUDE_CODE_USE_FOUNDRY=1`, with that provider's credentials.
- From the docs: *"Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK."*

### The first agent

The quickstart's Python agent finds and fixes crash bugs in `utils.py`:

```python
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, ResultMessage


async def main():
    # Agentic loop: streams messages as Claude works
    async for message in query(
        prompt="Review utils.py for bugs that would cause crashes. Fix any issues you find.",
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Glob"],  # Auto-approve these tools
            permission_mode="acceptEdits",  # Auto-approve file edits
        ),
    ):
        # Print human-readable output
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print(block.text)  # Claude's reasoning
                elif hasattr(block, "name"):
                    print(f"Tool: {block.name}")  # Tool being called
        elif isinstance(message, ResultMessage):
            print(f"Done: {message.subtype}")  # Final result


asyncio.run(main())
```

The TypeScript version is the same shape: `for await (const message of query({ prompt, options: { allowedTools, permissionMode } }))`, checking `message.type` for `"assistant"` and `"result"`.

How it works:

- **`query`** starts the agent loop and yields messages as Claude works. The loop ends when Claude finishes or errors.
- **`prompt`** is the task.
- **`allowed_tools`** pre-approves tools; **`permission_mode`** sets the baseline, here auto-approving file edits.
- The agent works in the folder you run it from, with access to that folder and its subfolders by default.

### Choosing tools

| Tools | What the agent can do |
| --- | --- |
| `Read`, `Glob`, `Grep` | Read-only analysis |
| `Read`, `Edit`, `Glob` | Analyze and modify code |
| `Read`, `Edit`, `Bash`, `Glob`, `Grep` | Full automation |

The same distinction as in [7.2](../../07-parallel-agents/02-custom-subagents/README.md): listing tools in `allowed_tools` **pre-approves** them, but *"the agent can still call the others, subject to your permission mode."* To limit the tool set itself, the docs say to pass it as `tools`.

Other options you'll reach for: `system_prompt` (in Python; `systemPrompt` in TypeScript) and `mcpServers` for MCP connections. The full lists are in the SDK's Python and TypeScript references.

### Deploying securely

When your agent runs on a server, on other people's input, the risks from [5.5](../../05-review-prs-and-security/05-security-model-and-data/README.md) grow. The docs' threat model: *"Agents can take unintended actions due to prompt injection (instructions embedded in content they process) or model error."* Their principles:

**Isolation.** Run the agent inside a boundary.

| Technology | Isolation strength | Overhead | Complexity |
| --- | --- | --- | --- |
| Sandbox runtime | Good (secure defaults) | Very low | Low |
| Containers (Docker) | Depends on setup | Low | Medium |
| gVisor | Excellent (set up correctly) | Medium/High | Medium |
| VMs (Firecracker, QEMU) | Excellent (set up correctly) | High | Medium/High |

**Least privilege.**

| Resource | Restriction |
| --- | --- |
| Filesystem | Mount only needed directories, prefer read-only |
| Network | Restrict to specific endpoints via a proxy |
| Credentials | Inject via a proxy rather than exposing them |
| System capabilities | Drop Linux capabilities in containers |

**Credentials outside the boundary.** *"Rather than giving an agent direct access to an API key, you could run a proxy outside the agent's environment that injects the key into requests. The agent can make API calls, but it never sees the credential itself."* Point Claude Code at the proxy with `ANTHROPIC_BASE_URL`.

**Watch what you mount.** *"Even read-only access to a code directory can expose credentials"*: keep `.env`, `~/.aws/credentials`, `*.pem`, `*.key` and similar files out of what the agent can see.

The docs' hardened container example uses, among others, `--cap-drop ALL`, `--read-only`, `--network none` with a proxy socket, a non-root `--user`, and the code mounted read-only (`-v /path/to/code:/workspace:ro`).

## Hands-on example

The syllabus marks this optional. It needs an API key and is billed to your Console account.

**Part A: the quickstart.**

1. Make a folder and install the SDK (Python commands above).
2. Set `ANTHROPIC_API_KEY`.
3. Create `utils.py` from the quickstart:

   ```python
   def calculate_average(numbers):
       total = 0
       for num in numbers:
           total += num
       return total / len(numbers)


   def get_user_name(user):
       return user["name"].upper()
   ```

4. Save the agent above as `agent.py` and run `python agent.py`. You'll see Claude's reasoning, lines like `Tool: Read` and `Tool: Edit`, and finally `Done: success`. Open `utils.py`: it now handles an empty list and a `None` user.

**Part B: a changelog writer.** [examples/changelog_agent.py](examples/changelog_agent.py) is a small, real tool. Your program runs `git log` itself and passes the commits in, so the agent never needs shell access: it can only read files and edit `CHANGELOG.md`. In your practice project, with the venv active:

```bash
python changelog_agent.py v1.2.0
git diff CHANGELOG.md
```

Review the entry. Then extend the program yourself: post the result somewhere, or fail if the last line isn't `OK`.

If you see `Not logged in` or `Invalid API key`, the key isn't set in the shell that runs the script.

## Use cases

| Situation | Why the SDK |
| --- | --- |
| A team tool (changelog writer, release-notes bot) | Your code collects inputs and handles outputs; Claude does the reasoning |
| An internal service that processes repositories from a queue | Runs on a server, logs each result, handles errors in code |
| A custom agent with your own tools | Define tools and MCP servers in code |
| A product feature built on an agent | Embed the agent loop; keep your own branding |
| A one-off script on your laptop | Usually **not** the SDK: use `claude -p` |

## Common mistakes

- **Expecting your Pro plan to pay.** → It doesn't; the SDK uses API keys and API billing. **Fix:** budget for it, and check usage in the Claude Console.
- **Keeping the key in `.env` and expecting it to load.** → `Not logged in`. **Fix:** export it, or load `.env` yourself before calling the SDK.
- **Giving `Bash` "just in case".** → The agent can run anything your user can, on untrusted input. **Fix:** do the shell work in your own code (like `git log` in the example) and give the agent the result.
- **Mixing up `allowed_tools` and `tools`.** → Tools you didn't list are still available under the permission mode. **Fix:** to restrict the set, use `tools`.
- **Deploying with the API key inside the agent's environment.** → A prompt injection could exfiltrate it. **Fix:** a proxy that injects credentials from outside the boundary.
- **Branding your product as "Claude Code".** → Not permitted. **Fix:** the docs allow "Claude Agent" or "\<YourAgentName\> Powered by Claude".

## Senior-engineer tips

- **Code what you can, prompt what you must.** Collecting commits, calling APIs and writing to databases are deterministic: do them in your program. Give the agent only the part that needs judgment.
- **Start read-only.** `Read`, `Glob`, `Grep` first. Add `Edit` when the agent needs to change files, and `Bash` last, inside a sandbox or container.
- **Make results checkable.** Same as headless mode: a final `OK`, or structured output your code validates before acting on it.
- **Isolate before you ship.** On a laptop, the sandbox is a good start. On a server, a container with no network except a proxy is the baseline.
- **Remember the SDK loads `.claude/`.** Skills, commands and memory from the project and `~/.claude/` load just like in Claude Code. On a server, decide deliberately what's in those folders.

## Try it yourself

- [ ] Run the quickstart agent and confirm it fixed both bugs. *(done when: `utils.py` handles `[]` and `None`, and you saw `Done: success`)*
- [ ] Run the changelog writer on your practice project and review its entry. *(done when: `CHANGELOG.md` has a correct entry you'd publish)*
- [ ] Extend the changelog writer: exit with an error if the last line isn't `OK`. *(done when: a forced failure makes the script exit non-zero)*
- [ ] Write down how you'd deploy it on a server: isolation choice, what's mounted, where the key lives. *(done when: three sentences that answer each with a reason from the security section)*

## Check your understanding

1. What's the difference between the Agent SDK and the Client SDK?
2. Which credentials can the Agent SDK use, and which plan pays?
3. What does `query` return, and how do you know when the agent is done?
4. In the changelog example, why does the program run `git log` instead of giving the agent `Bash`?
5. What's the docs' recommended way to keep an API key away from a deployed agent?

<details>
<summary>Answers</summary>

1. The Agent SDK runs Claude Code's agent loop with its built-in tools, permissions, sessions and hooks. The Client SDK calls the Claude API directly, and you write the tool loop yourself.
2. An API key (`ANTHROPIC_API_KEY`) or Bedrock, Vertex or Foundry credentials. It's API billing, not your Pro subscription.
3. An async iterator of messages (assistant text, tool calls, and a final result message). The result message, with its `subtype` such as `success`, marks the end.
4. To keep the agent's tools minimal. Deterministic work goes in code; the agent then can't run arbitrary commands, even if its input contains injected instructions.
5. A proxy outside the agent's boundary that injects the key into requests. The agent can make API calls but never sees the credential.

</details>

## Quick reference

| Item | Purpose |
| --- | --- |
| `pip install claude-agent-sdk` | Python package (3.10+) |
| `npm install @anthropic-ai/claude-agent-sdk` | TypeScript package (Node 18.14+) |
| `ANTHROPIC_API_KEY` | API key auth (API billing) |
| `CLAUDE_CODE_USE_BEDROCK=1` / `_VERTEX=1` / `_FOUNDRY=1` | Cloud provider auth |
| `query(prompt=..., options=ClaudeAgentOptions(...))` | Run the agent loop |
| `allowed_tools`, `permission_mode`, `system_prompt` | Common options (camelCase in TypeScript) |
| `tools` | Limit the available tool set |
| `AssistantMessage`, `ResultMessage` | Message types to handle |
| `ANTHROPIC_BASE_URL` | Send requests through your proxy |

## Sources

**Official docs:**

- [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview.md): what the SDK is, comparison with the CLI, Client SDK and Managed Agents, capabilities, authentication note, branding guidelines
- [Agent SDK quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart.md): prerequisites, install, API key, providers, the first agent in Python and TypeScript, running it, tools table
- [Securely deploying AI agents](https://code.claude.com/docs/en/agent-sdk/secure-deployment.md): threat model, security boundaries, least privilege, isolation options, proxy pattern, filesystem guidance

**Video companion (Udemy):** Role Play 25

---

[⬅ GitHub Actions](../04-github-actions/README.md) · [⬆ Phase 8](../README.md) · [Safety for unattended runs ➡](../06-unattended-run-safety/README.md)
