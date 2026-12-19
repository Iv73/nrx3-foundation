@AGENTS.md

## nrx3 standards in Claude Code

- The hooks in `.claude/settings.json` inject the project context at session start, check each file right after
  you edit it, and check your own work before you (or a subagent) may stop. Their findings are about your work: fix
  the cause. Never disable a hook, a rule or a test to get green (AG-26).
- Delegate code to the `developer` agent and reviews to the `standards-reviewer` agent, with the brief of WK-06.
- Parallel agents work only in separate worktrees (WK-05), and only when the human has allowed agents to commit:
  each worktree starts from the last commit and hands its work back as a branch. Then, in this order: commit the
  shared base (the slices and shared modules the tasks depend on); start each `developer` with
  `isolation: "worktree"`; each commits on its branch before it reports; have each branch reviewed
  (`standards-reviewer`, AG-37); merge it into yours (the stop check then verifies the merged files and runs the
  build and tests); delete the worktree and its branch (AG-19); start the work that depends on it. Without that
  permission, run the tasks one after the other in this tree.
- For design work (new module, layer, interface, pattern), use the `architecture-design` skill.
