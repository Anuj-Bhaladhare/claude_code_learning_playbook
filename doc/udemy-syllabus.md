# Claude Code – Complete Syllabus

**Course:** Claude Ecosystem - AI, Code, Cowork, M365 & Certification (Udemy, KRISHAI Technologies / Mayank Aggarwal)

**Claude Code scope:** Lectures 65–118, plus related lectures elsewhere in the course. Roughly 54 lectures, about 12.5 hours of video.

> Section names are grouped from the lecture titles; Udemy didn't show the original section headings. Summaries are brief descriptions based on each lecture's title and topic.

---

## Learning path at a glance

| # | Module | Lectures | Approx. time |
|---|--------|----------|--------------|
| 1 | Introduction to Claude Code | 65–68 | ~15 min |
| 2 | Setup & Installation | 69–72 | ~64 min |
| 3 | Sessions, Commands & Modes | 73–76 | ~48 min |
| 4 | Safety, Permissions & Configuration | 77–80 | ~57 min |
| 5 | First Project + Context & Token Management | 81–84 | ~85 min |
| 6 | Skills in Claude Code | 85–89 | ~69 min |
| 7 | Hooks | 90–94 | ~68 min |
| 8 | MCP (Model Context Protocol) | 95–99 | ~90 min |
| 9 | Sub-Agents | 100–104 | ~91 min |
| 10 | Agent Teams | 105–106 | ~45 min |
| 11 | Plugins, Scheduling & Automation | 107–111 | ~76 min |
| 12 | Capstone: Full-Stack Project | 112–118 | ~118 min |

---

## Module 1 – Introduction to Claude Code
- **65. Introduction of Claude Code** (9 min)
- **66. Claude Code Updated – Sep 2026** (2 min)
- **67. Claude Models** (3 min)
- **68. Claude Code Resource Zip** (1 min): course resource files to download
- Quiz 17 · Assignment 11: Explain Claude Code to a Non-Technical Colleague · Role Play 13

**Summary:** What Claude Code is: an agentic coding tool that reads your codebase, edits files and runs commands. Also covers the latest updates and which Claude model to use for which job.

## Module 2 – Setup & Installation
- **69. Claude Desktop** (15 min)
- **70. Claude Code – Setup and Installation** (17 min)
- **71. Claude Run Using API Key** (15 min)
- **72. Claude Run in IDE** (17 min)
- Quiz 18

**Summary:** Installing Claude Code; signing in with a subscription or an API key; and running it from the desktop app, the terminal, or an IDE such as VS Code.

## Module 3 – Sessions, Commands & Modes
- **73. Sessions, Commands, and Modes in Claude Code** (9 min)
- **74. Claude Code Commands: Cost and Context** (13 min)
- **75. Managing Sessions, Compact, and Rewind Commands** (12 min)
- **76. More Useful Claude Code Commands** (14 min)
- Quiz 19 · Assignment 12 · Role Play 14

**Summary:** How sessions work, and the slash commands for checking cost and context (`/cost`, `/context`). Using `/compact` to shrink a long conversation, `/rewind` to roll back changes, and resuming sessions. Also covers plan mode and the other working modes.

## Module 4 – Safety, Permissions & Configuration
- **77. Understanding Claude Code Permission Modes & Safety Settings** (19 min)
- **78. Mastering the .claude Directory** (10 min)
- **79. Mastering the Claude Folder Structure** (20 min)
- **80. The Anatomy of claude.md** (8 min)
- Quiz 20 · Assignment 13 · Role Play 15

**Summary:** The permission modes (ask, auto-accept, plan, bypass) and allow/deny rules. What lives in the `.claude/` folder: settings, commands, skills, agents and hooks. How `CLAUDE.md` gives Claude memory for a whole project.

## Module 5 – First Project + Context & Token Management
- **81. Building a Local React & TypeScript Kanban Board with Claude Code** (23 min)
- **82. Claude Code Context Management and claude.md Best Practices** (15 min)
- **83. Context Management and Avoiding Context Rot** (33 min)
- **84. How to Manage Tokens and Reduce Usage Costs** (14 min)
- Quiz 21 · Assignment 14 · Role Play 16

**Summary:** A hands-on build of a Kanban board app, followed by how to keep `CLAUDE.md` lean. Explains "context rot", where answers get worse as the context window fills up, and how to manage it with clearing, compacting and focused sessions. Ends with practical ways to cut token costs.

## Module 6 – Skills in Claude Code
- **85. Claude Skills** (16 min)
- **86. Custom Skills 2.0** (13 min)
- **87. Creating Custom Skills** (22 min)
- **88. Creating, Managing, and Sharing .skill Files** (14 min)
- **89. Skill vs Sub-Agent** (4 min)
- Quiz 22 · Assignment 15 · Role Play 17

**Summary:** Skills are reusable folders of instructions built around a `SKILL.md` file, and Claude loads one when a task needs it. Covers writing your own skills, packaging and sharing `.skill` files, and when to use a skill instead of a sub-agent.

## Module 7 – Hooks
- **90. Hooks in Claude Code** (11 min)
- **91. Adding Hooks in Project** (7 min)
- **92. Hooks Events** (11 min)
- **93. Hook Configuration** (15 min)
- **94. Hooks Demo** (24 min)
- Quiz 23 · Assignment 16 · Role Play 18

**Summary:** Hooks are shell commands that run automatically at set points in a session, such as before or after a tool runs, when you submit a prompt, or when a session stops. Covers how to configure them in settings and uses like auto-formatting, linting and blocking risky commands.

## Module 8 – MCP (Model Context Protocol)
- **95. MCP (Model Context Protocol)** (13 min)
- **96. More About MCP** (13 min)
- **97. Project of MCP** (22 min)
- **98. Connect MCP with Tavily** (27 min)
- **99. MCP or Skill?** (15 min)
- Quiz 24 · Assignment 17 · Role Play 19

**Summary:** MCP connects Claude Code to outside tools and data. Covers adding MCP servers, a project build, connecting the Tavily web-search MCP, and how to choose between MCP (for access to tools and data) and a skill (for know-how and procedures).

## Module 9 – Sub-Agents
- **100. Sub-Agents** (19 min)
- **101. More About SubAgent** (15 min)
- **102. SubAgent Architecture** (18 min)
- **103. Create Custom Sub-Agent** (24 min)
- **104. Project for Sub-Agent** (15 min)
- Quiz 25 · Assignment 18 · Role Play 20

**Summary:** Sub-agents are specialist helpers that each work in their own context window. Covers how they're structured, how to define custom agents in `.claude/agents/`, and how to hand work to them so the main session's context stays clean.

## Module 10 – Agent Teams
- **105. Teams in Claude Code** (10 min)
- **106. Building a Project with Agent Teams** (35 min)
- Quiz 26 · Assignment 19 · Role Play 21

**Summary:** Coordinating several agents on one larger project, with roles, handoffs and work running in parallel.

## Module 11 – Plugins, Scheduling & Automation
- **107. Plugins** (14 min)
- **108. Adding Plugin from the Marketplace** (16 min)
- **109. Scheduling Overview and Its Ways** (14 min)
- **110. Headless Mode** (13 min)
- **111. Claude Routines** (19 min)
- Quiz 27 · Assignment 20 · Role Play 22

**Summary:** Plugins bundle commands, skills, agents, hooks and MCP servers into one installable package, and can be added from a marketplace. Also covers running Claude Code without supervision: headless mode (`claude -p`) for scripts and CI, scheduled jobs, and routines.

## Module 12 – Capstone: Full-Stack Project
- **112. Project Intro** (13 min)
- **113. Adding Claude.md in the Project** (11 min)
- **114. Building Backend** (17 min)
- **115. Building Frontend** (25 min)
- **116. Adding Skill** (14 min)
- **117. Adding MCP** (23 min)
- **118. Summarize the Project** (15 min)

**Summary:** One end-to-end build that uses everything from the earlier modules: project memory, a backend, a frontend, a custom skill and an MCP integration.

---

## Related lectures elsewhere in the course
- **10. Claude Apps and Extensions – AI Code Excel**: where Claude Code fits in the wider ecosystem
- **14. Claude Model Overview**, **15. Prompt & Context Engineering**: core prompting skills
- **20–28. Skills (in the Claude app)**: the ideas behind skills, before the Claude Code version
- **36. What is MCP?**, **38. Creating Own Claude Connector**: an introduction to MCP
- **119–129. AI Fundamentals**: tokenization, context windows, memory, hallucination and temperature, which explain why context management matters
- **132–142. Production Readiness**: guardrails, evaluations, human in the loop, monitoring, fallbacks and audit logs
- **143. Claude Certified Architect (CCA-F)**
- **Role Play 25:** Automating a Recurring Ops Report with Claude Code

---

## Suggested study plan
1. **Week 1 – Basics:** Modules 1–4. Install Claude Code, learn the commands, and set up `CLAUDE.md` and permissions.
2. **Week 2 – Working efficiently:** Module 5 and lectures 122–124. Build the Kanban app and get comfortable managing context and tokens.
3. **Week 3 – Extending Claude:** Modules 6–8. Write a skill, add a hook and connect an MCP server.
4. **Week 4 – Multi-agent work and automation:** Modules 9–11.
5. **Week 5 – Capstone:** Module 12, then production readiness (132–142).

**Tip:** After each module, do the quiz and assignment, then practise the role-play. Explaining a concept in plain language is the quickest way to find out what you haven't understood yet.
