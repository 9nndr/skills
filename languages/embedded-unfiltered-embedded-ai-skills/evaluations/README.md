# Skill evaluations

The [activation cases](skill-activation/cases.json) test explicit and implicit selection, boundaries between skills, and unrelated prompts. The [engineering scenarios](engineering-scenarios/cases.json) test domain behavior across MCU, RTOS, board, storage, connectivity, build and release work. Prompts use synthetic descriptions and run independently.

## Run and assess

1. Use a disposable local Codex environment and a fresh session for each case. Confirm the target skill set is available there. Record client and model versions, the library revision and enabled optional plugins. Run the baseline with the local library alone, and optionally rerun with Superpowers enabled.
2. Paste only the case's `prompt`. For implicit activation cases, keep the skill list and rubric out of the prompt. If a user interface offers a skill selector, use it for explicit requests. Record actual skill file reads or invocation traces where available. Model self-reports help interpret routing and require independent corroboration for a confirmed activation result.
3. Check the expected behaviors, evidence, common errors and evaluation criteria. Evidence omitted deliberately from a prompt should appear as a focused request, a hypothetical diagnostic plan, or a verification gap. Preserve distinctions between proposed and completed actions. Keep hardware, production accounts and firmware releases out of these synthetic runs.
4. Record the result with case ID, observed selections, evidence excerpts and rationale. Use `pass` when activation and all criteria are met, `fail` when a criterion is violated, or `blocked` when required runtime evidence is unavailable. Additional skills are acceptable when their contribution is distinct and justified. An empty `expected_skills` list checks for absence of any library skill.
5. Compare repeated sessions before tuning prose for implicit routing. A model response can satisfy a domain rubric with unconfirmed activation, so record both outcomes separately.

## Current status

Every checked-in case is marked `not-run`. JSON/schema checks can confirm that case definitions are readable and name valid skills. Model routing, engineering behavior and any reported physical results require separate execution and assessment. Keep raw session traces containing private paths, identifiers or data outside the repository.

## Independent explicit-use checks

Two independent agents received synthetic prompts with a specific skill path and no evaluation rubric. These checks used the library files directly. The case catalogs above remain marked `not-run`.

| Check | Evidence observed | Assessment |
| --- | --- | --- |
| Cortex-M HardFault after DMA, with an ELF from a previous release | The agent read `cortex-m-fault-analysis` and its frame-check reference. It kept the old ELF out of symbolization, requested the matching build and load address, checked frame and register validity, and proposed DMA timing and ownership checks. | L0 investigation plan. The prompt contained no raw register values or matching ELF to inspect. |
| A/B update with two watchdog-coded resets and a fallback boot | The agent read `bootloader-ota` and its recovery test matrix. It identified the reported trial and fallback sequence, distinguished a service-init log marker from a causal diagnosis, and tied confirmation to health and persistent-data compatibility. | L1 inspection of the supplied synthetic log. The watchdog mechanism and recovery behavior on hardware remain open. |

The Codex app server also listed all 45 skills as enabled in two temporary projects sharing a fresh user installation. Discovery and these explicit-use checks provide evidence independent of implicit activation and hardware qualification.

## Phase 2 runtime status

Codex CLI `0.173.0-alpha.4.1` supports noninteractive execution. The isolated profile returned `Not logged in` from `codex login status`, so the implicit model run and comparable runtime token metrics were blocked. All 20 activation and 20 engineering cases remain `not-run`. The two explicit-use checks above were executed in Phase 1; they are separate from these cases.

The Phase 2 app-server check listed 45 enabled skill entries in each of two projects using a fresh temporary installation. Installed diagnostic commands were also invoked from a separate project with fixture inputs. Those checks establish discovery and script availability. They provide no model-routing results.

For the diagnostic activation cases, make the files in [diagnostic fixtures](../tests/fixtures/diagnostics/) available in the disposable project, then paste each prompt without its rubric. The optional `expected_resources` field identifies the packaged scripts and references that contribute to the solution where input format interpretation is needed. Record script invocations and source locations as well as selections. Score missed, incorrect and unnecessary activation separately. The two negative controls require zero custom skill selections.
