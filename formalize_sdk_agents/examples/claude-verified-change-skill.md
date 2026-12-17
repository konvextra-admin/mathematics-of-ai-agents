---
name: verified-change
description: Modify code, test it and commit the verified changes.
---

Representative shape of Claude Code `.claude/skills/verified-change/SKILL.md` (not installed under `.claude/` in this repo). See [PROBLEM_WITH_AGENTS.md](../../PROBLEM_WITH_AGENTS.md) Example 2 and [CLAUDE_SKILL_EXAMPLE.md](../CLAUDE_SKILL_EXAMPLE.md).

1. Modify the relevant source files.
2. Execute the unit test suite.
3. If all tests pass, commit the changes.
4. Otherwise, repair the code and repeat.