# Skill audit and token efficiency

The Phase 2 audit retained 45 independently installable skills and all 48 original topics. The three earlier consolidations still match the way the work is performed. No additional topic moved to a reference. The [catalog](skill-catalog.md) records ownership and the original mappings.

| Topics reviewed together | Activation distinction |
| --- | --- |
| Embedded debugging, Cortex-M faults, RTOS debugging, production failures | Bench correlation, exception-frame decoding, scheduler evidence and fleet attribution produce different outcomes and may have different inputs. |
| STM32, ESP32, FreeRTOS, driver development, communication protocols | Select for the device family, RTOS contract, driver lifetime or bus-attributed failure. Start with the layer that owns the decision. |
| Quectel, cellular, GNSS, BLE, IoT networking, network debugging | Separate module dialect and receiver behavior, registration stages, peer protocol, application delivery and transport fault isolation. |
| Linux, Yocto, build systems, cross-compilation, CI and releases | Distinguish a running target, recipe/task build, generic dependency graph, target ABI, pipeline execution and artifact acceptance. |
| Memory, performance, power and embedded multimedia | Select according to the budget or pipeline under investigation. A metric that explains another metric can be collected without loading a second skill. |
| Architecture, firmware implementation, C/C++, refactoring and code/design review | Choose according to whether the task owns boundaries, behavior, language correctness, preservation of existing behavior or evaluation of a proposed change. |
| Datasheets, schematics, validation, testing, requirements, risk and documentation | Published device guarantees, board evidence, verification artifacts and engineering decisions require different sources and output forms. |
| Firmware logging, security, storage, reliability and OTA | Keep observability, trust, data durability, supervision and image lifecycle independently addressable. |
| Engineering calculators and Python engineering | Use deterministic packaged calculations for supported models, and Python engineering for changes to tooling or new formats. |

The descriptions of likely neighbors were tightened where routing benefited. The audit found a full verification-level paragraph repeated in 22 skills and removed it while keeping each skill's evidence expectation. The reusable global instructions and verification guide retain the full definitions. General planning and systematic debugging remain optional Superpowers workflows. Embedded skills retain the domain evidence steps and load parsing formats or bench procedures on demand.

## Before and after

The baseline was captured from version 1.0.0 before skill edits. Both columns use the same lexical estimate and count scope.

| Estimate | 1.0.0 | 1.1.0 |
| --- | ---: | ---: |
| Discoverable skills | 45 | 45 |
| Discovery overhead, names plus descriptions | 2,010 | 1,949 |
| Discovery plus optional global instructions | 2,622 | 2,634 |
| Descriptions alone | 1,780 | 1,719 |
| All SKILL.md files with frontmatter | 21,851 | 21,151 |
| Optional reference Markdown | 2,241 | 4,837 |
| Global AGENTS.md | 612 | 685 |
| Distinct repeated instruction lines | 1 | 0 |
| Description-pair similarity candidates at 0.25 | 0 | 0 |

For the recorded 1.0.0 to 1.1.0 comparison, combined discovery and optional global instructions increased by 12 estimated units. Estimated raw discovery text fell **3.0%**, and total entrypoint text fell **3.2%**. Optional references grew to document the new diagnostic contracts. In 1.1.0 the largest estimates are Cortex-M fault analysis (577), GNSS development (552), RTOS debugging (547), Yocto development (544) and embedded C/C++ (525). Shorter references and global instructions are intentional where the material fits; the size guidance is a review aid.

For 1.1.1 the wording change to Cortex-M triage brings discovery to 1,952 and the combined estimate to 2,637, including 685 units of optional global instructions. Skill entrypoints total 21,189 and optional references total 5,094.

## Reproduce and interpret

```bash
python3 -B scripts/skill-tokens.py
python3 -B scripts/skill-tokens.py --verbose
python3 -B scripts/skill-tokens.py --json
python3 -B scripts/skill-tokens.py --root /path/to/reviewed-checkout --json
```

The available Python environment had no `tiktoken`. The estimator scans word and punctuation groups, assigning each group at least one unit and one unit per six UTF-8 bytes rounded up. Discovery totals add syntactic name and description text only. Pair similarity uses Jaccard overlap of unique description words of four or more letters. The instruction check counts exact normalized lines of at least ten words that appear in multiple skills. These checks can miss semantically duplicate text and can flag shared vocabulary whose usage differs.

Runtime usage metrics and controlled before/after quality scores were unavailable in the signed-out disposable Codex profile. File-size estimates exclude client wrappers, model-specific encoding, selected tool outputs, provider accounting, cached context and model decisions about reference loading. Use these numbers to inspect growth, then compare the same synthetic cases, model and reasoning settings with an authorized isolated client. Record correct routing and behavior together with token metrics. [Evaluation evidence](../evaluations/README.md)
