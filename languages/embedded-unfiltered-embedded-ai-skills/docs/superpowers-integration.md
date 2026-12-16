# Superpowers integration

Superpowers supplies general development methods for design, planning, testing, debugging, review and branch completion. Use an embedded skill for the domain evidence and use a Superpowers workflow when the client exposes it and the task calls for it.

## Install separately

In the Codex app, open **Plugins** in the sidebar, find **Superpowers** in Coding, and select **+**. In the Codex CLI, use `/plugins`, search for **Superpowers**, and select **Install Plugin**. Check the publisher or source against the official project. Start a session and check that the workflow you intend to use is accessible. IDE plugin UI and organization availability can vary. [Upstream Codex installation](https://github.com/obra/superpowers#codex-app)

| General workflow | Embedded complement and standalone path |
| --- | --- |
| brainstorming, writing-plans | `requirements-engineering` and `embedded-architecture` set budgets, interfaces and acceptance criteria. Capture assumptions, options, and a sequenced plan with evidence checkpoints. |
| executing-plans, subagent-driven-development, dispatching-parallel-agents | `firmware-development` defines changes around hardware and concurrency boundaries. Execute in order when dependencies overlap. Partition independent tasks and their review only where authorized. |
| systematic-debugging | `embedded-debugging` adds boot-state preservation and synchronizes fault, firmware and bench evidence. Form competing hypotheses and choose a measurement that separates them. |
| test-driven-development, verification-before-completion | `firmware-testing` and `hardware-validation` define host, simulation and bench tests. Capture baseline and acceptance evidence at the appropriate verification levels. |
| requesting-code-review, receiving-code-review | `embedded-review` prioritizes findings such as race, timing and persistence failures. Reproduce or explain each material finding before updating the change. |
| using-git-worktrees, finishing-a-development-branch | `build-system-engineering` and `firmware-release-management` preserve the build tuple, artifact identity and release evidence. Isolate out-of-tree products and review test results before authorized Git or release actions. |
| writing-skills | Use the installed Codex `skill-creator` and this library's [development guide](development-guide.md) to write and validate a bounded skill with realistic activation cases. |

Workflow names refer to the upstream project and can vary with plugin version. Superpowers is an optional MIT-licensed project by Jesse Vincent and contributors. This library includes original embedded guidance and links to upstream resources. [Workflow documentation](https://github.com/obra/superpowers#the-basic-workflow) · [Upstream license](https://github.com/obra/superpowers/blob/main/LICENSE)
