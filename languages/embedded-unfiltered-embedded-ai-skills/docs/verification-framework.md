# Verification framework

| Level | Evidence | Example |
| --- | --- | --- |
| L0 | Conceptual reasoning, estimates and assumptions | Estimate the buffer required during a blocked consumer interval. |
| L1 | Static inspection and documentation | Check buffer ownership in source and compare configured rates against the exact device manual. |
| L2 | Build verification | Record a successful target build with compiler, options, configuration and output identity. |
| L3 | Software tests or simulation | Exercise overrun, ring wrap and recovery in a deterministic harness. |
| L4 | Physical hardware tests | Capture DMA and receive behavior under worst-case timing on an identified board. |
| L5 | System qualification against defined requirements | Execute the approved throughput and recovery matrix, recording coverage and deviations. |

Treat the levels as internal reporting categories. A successful build verifies the build configuration used. Hardware correctness requires target evidence. Claim a level only for the deliverable or acceptance criterion the evidence covers.

For each substantial result, record the requirement or hypothesis, artifact and version, environment, command or procedure, expected and actual outcome, level achieved, evidence location, and remaining risks. Label measurements, calculations and estimates distinctly. Record missing, failed, skipped and blocked checks explicitly. Keep confidential artifacts in approved local storage and link only sanitized summaries where appropriate.

## Initial library verification

- **L1** — The repository validator accepted 45 skill definitions and five profiles. Skill Creator independently accepted all 45 definitions. Bash syntax checks passed for the four shell entry points. ShellCheck was unavailable.
- **L3** — All 35 unit and integration tests passed in a temporary Python 3.14.4 environment with PyYAML 6.0.3 and disposable home directories. Tests included dry-run behavior, conflicts, concurrent deployment exclusion, rollback on a simulated ownership write error, safe removal and calculator output from an installed copy.
- **L3** — Codex CLI `0.173.0-alpha.4.1` returned 45 enabled user-scoped entries from `skills/list` in each of two disposable projects. Each entry resolved to the installed path in the same temporary home.
- **Model and target evidence** — Two explicit-use checks are recorded separately from the 32 unrun catalog cases. Target builds, physical hardware tests and system qualification were outside these runs. [Evaluation status](../evaluations/README.md)

## Phase 2 library verification

- **L1** — The repository validator and Skill Creator accepted all 45 definitions. The catalog check confirmed 48 distinct original topics and all three existing consolidations. Bash syntax checks passed for all five shell entry points. ShellCheck was unavailable.
- **L2 and L3** — GCC 15.2 produced a disposable host ELF, GNU ld map and GCC .su file. The diagnostic commands found 34 output sections, one static frame and four load segments. The segment count agreed with GNU readelf.
- **L3** — The full isolated suite passed 59 tests. Recovery tests killed deployment processes before or after the manifest commit, then tested restoration, retention of the committed update, retry after partial recovery and refusal to overwrite local additions.
- **L3** — Codex CLI `0.173.0-alpha.4.1` discovered all 45 enabled skills in each of two temporary projects sharing one user installation. All eight installed diagnostic entry points were called with fixture data from a separate project. Model-based activation and actual usage metrics were blocked by the signed-out disposable profile. [Evaluation status](../evaluations/README.md)

## 1.1.1 corrective verification

- **L1** — The repository validator accepted 45 skills and five profiles. Skill Creator accepted the Cortex-M definition. Bash syntax checks passed on all five shell entry points. ShellCheck was unavailable.
- **L2 and L3** — A synthetic GNU ld build produced a map with a 128-byte `vectors` section, a 16-byte `.text` section and a 16-byte wrapped output section. The analyzer reported all 160 bytes with zero unparsed section rows.
- **L3** — All 66 automated tests passed with disposable home directories. New regressions covered late file creation and modification, a write through an open handle after uninstall, a collision during publication, map coverage and overlap, per-task runtime bounds, secret-free default BitBake output, and bounded size reports. The existing process-interruption and recovery tests passed. Installed diagnostic commands ran in a separate project during the suite.
- **L3** — Codex listed all 45 enabled installed skills in each of two disposable projects. The Cortex-M activation case remains a definition awaiting a model run.

## Cross-platform installer verification

- **L1** — On Windows 11 with Python 3.11.9 and PyYAML 6.0.4, `python -B scripts/validate-skills.py` accepted 45 skills and five profiles. All six Bash entry points passed `bash -n`.
- **L3** — The original Windows baseline discovered 45 tests and reported three errors: the installer module could not import `fcntl`, the FIFO test called a POSIX API, and the file-symlink test required privileges. The updated `python -B -m unittest discover -s tests` suite ran 74 tests with 72 passes and two skips for those platform-specific FIFO and file-symlink cases. Native junction tests ran. The suite exercised all five profiles, both scopes, all six native PowerShell wrappers, process interruption and rollback, Windows sharing violations, and installed diagnostics from an unrelated working directory. Linux, macOS and the second Python version are configured in CI. WSL2 was unavailable locally.
- **L3 runtime discovery** — The VS Code bundled Codex CLI `0.174.0-alpha.17` returned one enabled `repo` entry from `skills/list` in the temporary project where it was installed and zero in a peer project. Redirecting the Python installer home did not redirect the runtime's Windows profile lookup. Copying the installed packages into the isolated legacy `CODEX_HOME/skills` path produced 45 enabled `user` entries in each project. The local `codex debug prompt-input` output contained the explicit skill mention and an installed skill path. The isolated profile was signed out, so model execution of the selected skill remains unverified.

## Installer safety corrections

- **L1** — The validator accepted all 45 skills and five profiles. All six Bash wrappers passed syntax checks. Workflow YAML parsed and contained the expected six OS and Python combinations.
- **L3** — Windows 11, Python 3.11 and Windows PowerShell 5.1 ran 80 tests with 78 passes and two platform-specific skips. Fault injection covered source and destination parent substitution, manifest-write failure after publication, identity substitution during recovery, committed transaction archive failure, and interruption during recovery. All six PowerShell wrappers preserved exact arguments and exit codes. The real installer also installed and removed a skill from an ordinary Windows path longer than 260 characters. PowerShell 7, native Linux and macOS, and WSL2 did not run locally.

## Detachment and journal activation follow-up

- **L1** — The validator accepted 45 skills and five profiles. All six Bash wrappers passed syntax checks. The workflow YAML parsed with six OS and Python combinations. GitHub did not have a registered workflow for this checkout, and dispatch returned HTTP 404. No hosted jobs ran.
- **L3** — The Windows baseline ran 80 tests with 78 passes. The corrected suite ran 84 tests with 82 passes, no failures, and the same two platform-specific skips. New fault injection covered unmanaged and byte-identical replacements before detachment, edits to the same directory, replacement after the CLI's first inventory check, interruption around initial journal creation and activation, and recovery with a substituted or unidentified backup. Native Junction tests rejected reparse points at the source parent, destination parent, and source leaf.

## v1.2.0 candidate verification

- **L1** — The merged tree matched the independently reviewed PR head exactly. The v1.2.0 candidate validated all 45 skills and five profiles, and all six Bash wrappers passed syntax checks.
- **L3** — All six hosted jobs on Python 3.11 and 3.14 passed for the [merged implementation](https://github.com/embedded-unfiltered/embedded-ai-skills/actions/runs/47688819440). The local v1.2.0 Windows suite ran 85 tests with 83 passes, no failures, and two platform-specific skips. A temporary source archive was inspected and extracted, and its complete profile installed all 45 skills into an isolated project.
- **L3 smoke tests** — Windows Codex CLI `0.174.0-alpha.17` read the installed project copy of the explicitly named calculator skill and ran the bundled ADC calculation, returning code 512 for a 10-bit ADC with a 2.5 V reference and 1.25 V input. A separate prompt named no skill, and Codex selected and ran the project-scoped Cortex-M fault decoder. The same decoder produced byte-identical JSON on two direct runs using the synthetic snapshot. These checks cover the two exercised prompts and the offline fixture.
