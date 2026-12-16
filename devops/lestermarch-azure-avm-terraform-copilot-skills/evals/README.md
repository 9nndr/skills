# Evaluations

This directory holds the evaluation prompts, the per-iteration outputs, the grading rubric results, and the aggregate benchmark for the `azure-avm-terraform` skill set. It exists so anyone can see whether (and where) the skills actually move the needle versus a vanilla LLM answering the same question — and so we can iterate honestly.

## Method

Each evaluation pits two configurations against each other on the same prompt:

- **`with_skill`** — a `general-purpose` subagent told to load `agents/avm-tf.agent.md` and the relevant `skills/avm-tf-*/SKILL.md` files first, then answer.
- **`without_skill`** (baseline) — the same subagent answering from general knowledge and public web sources only. **No** local skill files loaded.

Both subagents save a markdown response to `outputs/response.md`. Each response is graded against a fixed set of assertions in [`evals.json`](./evals.json) — produce a `grading.json` per run, then [`scripts/aggregate_benchmark.py`](https://github.com/anthropics/skills) (from Anthropic's `skill-creator`) aggregates pass rates, times, and tokens into `benchmark.json` and `benchmark.md`, and a static `review.html` renders the side-by-side comparison.

### Run layout

```
evals/
├── evals.json                                # prompts + per-eval assertions (the rubric)
└── iteration-N/
    ├── benchmark.json                        # aggregate stats
    ├── benchmark.md                          # human-readable summary
    ├── review.html                           # standalone side-by-side viewer (open in a browser)
    └── eval-<name>/
        ├── with_skill/run-1/
        │   ├── outputs/response.md           # the subagent's answer
        │   ├── grading.json                  # per-assertion pass/fail + evidence
        │   └── timing.json                   # duration + tokens
        └── without_skill/run-1/
            └── (same structure)
```

### Caveats

- **`n=1`** per configuration in iteration-1 — these results are directional, not statistically significant. Stronger evals would re-run each prompt 3+ times. The signal here is large enough (+46pp) that the direction is clear, but treat single-decimal pass-rate changes with suspicion.
- **Grading was done by hand** with evidence citations against each assertion. The assertion set is fixed in `evals.json`; the grader judgement applied to map response text to pass/fail is documented in each `grading.json`'s `evidence` field, so you can re-grade if you disagree.
- **The `with_skill` subagent ran on the same model family as the baseline** — the delta isn't "smarter model wins", it's "same model with skills loaded wins".

## Headline numbers — iteration 1

> **Open the standalone viewer:** [`iteration-1/review.html`](./iteration-1/review.html) — best way to read the side-by-side outputs.
> **Aggregate summary:** [`iteration-1/benchmark.md`](./iteration-1/benchmark.md)

| Eval | with-skill | baseline | Δ |
|---|---|---|---|
| [`search-service-azapi-migration`](./iteration-1/eval-search-service-azapi-migration/) | **13 / 13 (100%)** | 5 / 13 (38%) | **+62 pp** |
| [`propose-new-resource-module`](./iteration-1/eval-propose-new-resource-module/) | **10 / 10 (100%)** | 7 / 10 (70%) | **+30 pp** |
| **Overall** | **23 / 23 (100%)** | 12 / 23 (52%) | **+46 pp** |

### What the baseline got wrong (and the skill corrected)

These are the assertion failures from the baseline runs that the with-skill runs passed. They're a good lens on what the skill set is *for*.

**`search-service-azapi-migration` (8 baseline failures):**

- ❌ Used the wrong `resource_types` key convention (`search_service` instead of TFFR6's `search_search_services`) — see [TFFR6](https://azure.github.io/Azure-Verified-Modules/spec/TFFR6) for the snake_case-ARM-type rule.
- ❌ Hard-coded the `timeouts` block inline with `default = "30m"` — violates [TFFR7](https://azure.github.io/Azure-Verified-Modules/spec/TFFR7), which requires `dynamic` blocks driven by a top-level `var.timeouts` defaulting to `null`.
- ❌ Never mentioned [`aztfmigrate`](https://github.com/Azure/aztfmigrate) — the Microsoft-supported AzureRM → AzAPI migration tool.
- ❌ Explicitly said `A moved block is not the right tool here.` and recommended a manual `terraform state rm` + `terraform import` dance instead.
- ❌ Recommended a **major version bump** — directly contradicts [SNFR12](https://azure.github.io/Azure-Verified-Modules/spec/SNFR12) (AVM modules stay in `0.x.y` until AVM GA).
- ❌ Cited **zero** AVM spec IDs.
- ❌ Section explicitly titled **"Standard interface resources: keep them on `azurerm_*`"** — contradicts the current [TFFR3](https://azure.github.io/Azure-Verified-Modules/spec/TFFR3) ("AzureRM MUST NOT be used as a convenience alternative to AzAPI"), which applies to lock / role assignment / diagnostic setting / private endpoint too.

**`propose-new-resource-module` (3 baseline failures):**

- ❌ Wrong repo name: `terraform-azure-avm-res-devcenter-devcenter` (should be `terraform-azurerm-...`) and wrong Registry source: `Azure/avm-res-devcenter-devcenter/azure` (should be `/azurerm`). The "/azurerm" suffix is mandated by the Terraform Registry's provider-segment naming, not a statement about implementation provider.
- ❌ No mention of the canonical `Azure/terraform-azurerm-avm-template` repo.
- ❌ No mention of the `test` GitHub environment, OIDC federated identity, `ARM_CLIENT_ID`/`ARM_SUBSCRIPTION_ID`/`ARM_TENANT_ID` secrets, or the rule against service principal secrets — all crucial for actually getting CI green.

### Where the skill could still improve

Even at 100% on this rubric, the with-skill runs aren't perfect. Manual review notes:

- **`search-service-azapi-migration`** quoted `Microsoft.Search/searchServices@2024-06-01-preview` as the default API version. That preview should be replaced with the latest stable when one ships — the skill doesn't yet have a workflow for "look up the current stable API version", which is something Microsoft's in-repo `azure-schema` CLI handles.
- **`propose-new-resource-module`** generated the example `_header.md` quick-start block with reasonable defaults but didn't link out to the existing AVM module index check — it's possible a DevCenter module already exists. (The baseline answer actually opened with this caveat; the with-skill answer should too.)
- The 100% pass rate on the new rubric is partly a measure of how well the rubric matches the skill content — small bias toward "we wrote the test to match the lesson". A more rigorous next iteration would broaden the rubric to AVM points the skill *doesn't* yet cover (e.g. `customer_managed_key` shape, pattern-module versioning, deprecation policy mechanics).

## Reproducing

1. Pick a prompt from [`evals.json`](./evals.json).
2. Spawn two parallel subagents (or two separate model sessions):
   - **with_skill**: instruct the agent to load `agents/avm-tf.agent.md` and the SKILL.md files it routes to before answering.
   - **without_skill**: instruct the agent to answer from general knowledge only (no local file access).
3. Save each `response.md` under `iteration-N/eval-<name>/{with_skill,without_skill}/run-1/outputs/`.
4. Grade against the `assertions` array in `evals.json`; write `grading.json` files with the `text`, `passed`, `evidence` field shape.
5. Aggregate with `python -m scripts.aggregate_benchmark <iteration-dir> --skill-name azure-avm-terraform` (from a checkout of Anthropic's `skill-creator`).
6. Render the viewer with `generate_review.py --static review.html`.

## Updating the rubric

The assertions in [`evals.json`](./evals.json) should evolve as the AVM Terraform specs evolve — `evals.json` is the place to encode "what should the skill teach right now". When you bump a SKILL.md, ask "what assertion would I add to catch a regression of this?" and add it.
