# Cross-agent evaluation protocol

The 12 cases in [evals/cases.json](../evals/cases.json) have prompts, isolated fixture inputs and three explicit criteria each. Prepare four default client tracks (48 evaluations total):

```sh
python scripts/evaluate.py prepare .eval-results/run-1
python scripts/evaluate.py summarize .eval-results/run-1
```

Each case begins as NOT RUN. Install the exact same skill version in Codex, Claude Code, Gemini CLI and GitHub Copilot (or select client labels with --agents). For each case open a fresh session in its workspace, submit prompt.txt, and save the actual transcript to the case directory. Disable automatic external modifications; use synthetic fixtures only. Record client/model version and actual commands. Review criteria manually; enter pass/fail/not_run with concrete evidence, set the aggregate case status, and provide transcript filename. Summarize rejects invalid, missing or unsupported scores; it cannot establish truth of human-entered evidence.

Do not upload proprietary transcripts or secrets. The harness does not invoke clients, models, APIs or paid tools, and it never produces an automatic AI-quality score. Publish measured results only after actual sessions and human/independent evaluation. Any observed failed criterion makes the case FAIL, even if other criteria remain unscored. A case with no observed failures stays NOT RUN until all criteria pass.
