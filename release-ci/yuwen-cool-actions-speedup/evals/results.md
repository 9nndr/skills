# Evaluation record

## Method

Each benchmark is a public repository whose maintainers later merged a CI speedup PR.

**Setup.** An agent gets the repository at the PR's base commit, plus only the CI runs created before the PR. It has no access to pull requests, later commits or web search, and GitHub is read-only.

**Scoring.** The agent's findings are scored against the PR's own changes, using a rubric written before any agent output was read:

- **1** — cause named, with evidence pointing at it
- **0.5** — right area, but the cause is vague, or the fix is weaker than the maintainers'
- **0** — missed

Where the maintainers lowered pre-merge assurance (dropping a matrix leg, gating tests off PRs), naming the cause and proposing the change as a user decision earns full credit.

**Conditions.** Two conditions per repository, each with a budget of about 45 tool calls, using the same model. Each condition ran once.

- **skill** — this skill, at the version shown
- **prompt** — the widely shared 10-point CI prompt by @HiTw93, the strongest cheap baseline found

**Version freeze.** Each version was frozen before that round's PR descriptions were read. Repositories whose answers had been seen were never reused to score a later version.

## Results

| Round | Skill version | Repositories (stack) | skill | prompt |
|---|---|---|---|---|
| 1 | v3 | kirby (PHP), globalize (Ruby), PebbleOS (C), Qcodes (Python) | 7 / 14 | 5.5 / 14 |
| 2 | v6 | aws-durable-execution-sdk-js (TS), tripper (Python), haskell-server-sdk (Haskell) | 7 / 11 | 8 / 11 |
| 3 | v7 | airi (TS monorepo), InvenTree (Python/Django), agent-beacon (Go) | 6.5 / 13 | 8 / 13 |
| 4 | v8 | liboqs (C), ElasticPress (PHP/JS e2e), BenchmarkDotNet (C#) | 3 / 6 | 3.5 / 6 |
| **Total, rounds 1–4** | | 13 repositories | **23.5 / 44** | **25 / 44** |
| 5 | v9 | react-window (TS), friendica (PHP), feed-flow (Kotlin Multiplatform), contour (C++) | 10 and 10.5 / 21 | 10.5 and 13.5 / 21 |
| 6 | v10 | evolu (TS), cuprate (Rust), mapforge (Ruby), scalardb (Java) | 11.25 / 26 † | 12 / 26 † |
| 7 | v11 | turso (Rust), tinygrad (Python), Campus-Backend (Go), pybind11 (C++) | 14 / 36 † | 16.25 / 36 † |

† Two runs per condition; mean of two independent graders (the author, and Codex grading blind to the condition).

Control: on pallets/flask, which is already fast, the skill reported "already fast" and proposed one 1–2 s cleanup.

Not in the totals:

- **sorrycc/Mayoi #102 (Go)** shaped the design, so it is not independent evidence.
- **One private repository** was diagnosed with no ground truth; its real run is below.

## Round 5: two runs per condition

Round 5 used four repositories no earlier version had seen, and ran each condition twice to see how much one run varies.

| Repository | items | skill run 1 | skill run 2 | prompt run 1 | prompt run 2 |
|---|---|---|---|---|---|
| react-window | 5 | 2.5 | 2.5 | **4.5** | 4 |
| friendica | 4 | 2 | 2 | 2 | 2 |
| feed-flow | 6 | 3 | 3 | 2 | **4.5** |
| contour | 6 | 2.5 | 3 | 2 | 3 |
| **Total** | 21 | 10 | 10.5 | 10.5 | **13.5** |

- **The prompt won this round**, 24 to 20.5 over two runs. Its agents applied more equivalent hygiene changes: a Playwright container instead of apt installs, sharding, pnpm caching, moving detekt and Android tests off macOS.
- **The skill varied less**: 10 and 10.5 against 10.5 and 13.5. One run per condition, as in rounds 1–4, can swing a repository by two points.
- **The skill still proposed what it could have made.** v10 tells it to make every invariant-keeping change once the user has asked for changes. v10 is not yet evaluated.
- **Contamination check:** one prompt run invoked the installed skill and was rerun with skills disabled; a transcript search found no skill use in any other run.

## Rounds 6 and 7: two graders

From round 6, Codex scored every output blind to the condition against the same written rubric, alongside the author.

| Round | grader | skill | prompt |
|---|---|---|---|
| 6 (v10) | author | 10.5 | 11 |
| 6 (v10) | Codex | 12 | 13 |
| 7 (v11) | author | 12.5 | 15.5 |
| 7 (v11) | Codex | 15.5 | 17 |

- **Both graders put the prompt slightly ahead** in both rounds, by 0.5 to 3 points out of 26 or 36. Across rounds 1–7 the two methods stay within noise of each other, with the prompt a little ahead.
- **v11 made the skill act.** In round 6 one skill run applied no wait-reducing change at all; in round 7 every skill run made its equivalent changes.
- **Where the skill still loses:** it sees a cheap item, judges the saving small and leaves it (Campus-Backend: `go build -a`, a server compiled twice; both runs). The prompt's agents just fix such items.
- **Where only the skill won:** turso's simulator ran an unoptimized debug build (one seed 534 s vs 41 s for the maintainers); both skill runs found it and measured it locally, neither prompt run did. Similar depth finds outside the rubric: scalardb's `GroupCommitter.close()` sleeping before its first check on every test teardown; cuprate's fast-sync proptest building a database per case (233 s to 7 s locally).
- **Repositories where both failed:** tinygrad (1 of 20 points across four runs) and scalardb (0 of 4): the maintainers' changes were inside the test runner's own options.
- **Contamination and slips:** two round-6 repositories had their PR commits on the default branch before the PR opened; their first runs were discarded and the clones re-pinned before those commits. One round-7 prompt run read one log from after the cutoff and said so; its timing data came from before it.

## Real run

On a private repository, the skill's agent removed repeated work inside the tests and split one serial CI job into six parallel ones. On real GitHub Actions, dispatch against dispatch:

| | default branch | change branch |
|---|---|---|
| run 1 | 35m09s | 9m04s |
| run 2 | 30m07s | 6m28s |
| tests | 4,121, all passing | the same 4,121 by name, all passing |

Runner minutes stayed about the same (about 32 against 30–35). One repository, two runs per side.

## Four-way comparison on six repositories

Six of the benchmark repositories were rerun with two more conditions, under the same rules and rubric:

- **github-actions-efficiency**: GitHub's awesome-copilot skill. It is instructions only and was unchanged since May 2026.
- **StarSling ci-speedup**: commit aca4bae, 98 detection patterns and about 3.6 MB of scripts. It was run through its lower-level scripts, because its entry point has no time pin.

Scores below are out of each repository's ground-truth items.

| Repository | items | this skill* | HiTw93 prompt | GitHub skill | StarSling |
|---|---|---|---|---|---|
| airi | 6 | 3 | **4.5** | 2.5 | 2 † |
| PebbleOS | 2 | **2** | 1 | 1 | 1 † |
| ElasticPress | 4 | 1.5 | **3** | 1 | 1 |
| liboqs | 1 | **1** | 0.5 | 0.5 | 0.5 |
| aws-durable-execution-sdk-js | 2 | **2** | 1 | **2** | 1.5 |
| tripper | 6 | 2.5 | **4.5** | 3.5 | 2.5 |
| **Total** | 21 | 12 | **14.5** | 10.5 | 8.5 |

\* The version that was current in that repository's round (v3 to v8), not the current version.
† Ran without complete run data: the GitHub API quota was exhausted.

**Cost and friction per audit**

| | API calls | Wall time | Notes |
|---|---|---|---|
| This skill | ~60–100 | `ci_diagnose.py` about 1 minute | after the job-level log change, logs are about 20 MB |
| HiTw93 prompt | agent's own | similar to ours | — |
| GitHub skill | agent's own | similar to ours | — |
| StarSling | 580–1,744 | 15–115 minutes | details below |

StarSling's friction in this evaluation:

- Four of its six runs hit the 5,000/hour limit, partly because some ran in parallel. Its error message then reported a `gh` auth failure.
- A data pass ran for 10–22 minutes with no progress output.
- Its report verifier failed on every run, partly because of how it had to be invoked here.
- It wrote files into its own skill directory.
- Its static scan had false positives: reusable workflows, `npm install eslint`, submodule use.

**Reading.** The model does most of the work. All four conditions found the cheap, obvious items, and differences are within about ±30% on six repositories with one run each.

- The prompt wins on breadth hygiene.
- This skill and the GitHub skill win on causes inside tests.
- StarSling's deterministic catalog did not translate into more ground-truth items here, and it costs the most to run.

## What the numbers show

1. **Overall, a tie.** The difference of 1.5 points over 44 items, from one run per condition, is within noise.

2. **The two methods win different items.**

   *The skill was stronger on causes inside tests and build scripts:*
   - PebbleOS: a quadratic CMake configure step.
   - aws: five tests each waiting 30 s in real time. The log pause detector found it first.
   - liboqs: two algorithms' valgrind leak tests named, with the gating left as a user decision.
   - BenchmarkDotNet: two thirds of the integration time traced to per-test compilation.

   *The prompt was stronger on cheap setup and hygiene waste off the slowest chain:*
   - tripper, airi, ElasticPress: superseded runs, docs-only PRs, Dockerfile layer order, browser and data caches, `--with-deps` installs.

3. **The skill is more cautious, and some lost points come from that.** It hands assurance-lowering changes to the user, as its hard rules require. The prompt agents more often made large edits: 13 files, deleted jobs, replaced service containers. The rubric scores what maintainers did, not the risk taken.

4. **Neither found everything.** Both missed:
   - a WhiteNoise static-file scan repeated on every test request (InvenTree);
   - PATH-wide tool discovery in tests (agent-beacon);
   - Playwright recording traces and videos for every test (ElasticPress);
   - ESLint's mtime cache strategy breaking on fresh checkouts (airi).

## How the skill changed in response

- **v4:** scan the next-slowest chain; frozen-cache and redundant-install log signals; smallest change first.
- **v5:** the report requires a per-test scan.
- **v6:** `ci_diagnose.py` downloads logs and lists leads mechanically, including pauses where the log goes silent. Every lead needs a verdict.
- **v7:** a static hygiene scan of workflow files; reuse a result before making its computation faster.
- **v8:** a 16-item breadth checklist adapted from the prompt, with a verdict per item.
- **v9:** fix equivalent checklist items at the root instead of working around them. Evaluated in round 5.
- **v10:** once the user has asked for changes, make every change that keeps the invariants. Evaluated in round 6: agents still left changes as proposals because they could not measure them here.
- **v11 (current):** not being able to measure a change is no reason to leave it unmade; "proposed" only for changes that lower assurance, change product code or change what a test observes. Six more symptoms in the code-layer reference (man-db triggers, blocking service containers, caches slower than installs, browsers per runner, inherited preload variables, tests run twice). Evaluated in round 7.

## Limits

- **Small sample:** one run per condition per repository in rounds 1–4, two in round 5, with one model and host.
- **Single grader:** scores were assigned by one grader against a written rubric.
- **Little timing data:** one real run, on one repository; benchmark changes were never pushed.
- **Two graders from round 6:** rounds 1–5 had one.
