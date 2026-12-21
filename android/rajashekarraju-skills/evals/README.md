# Advisory evaluations

Use [the case catalog](cases.json) for broader coverage. Run the pilot on public synthetic inputs.

## Representative pilot cases

1. **Superseded refresh** (`kotlin-concurrency`). In an isolated directory, make two copies of
   [the generation fixture](../examples/request_generation.py). Remove
   `or generation != state.generation` in the faulty copy.
   Keep the original as the control. Ask the agent to prevent superseded refresh results from
   changing the current state. The fixture must pass for supersession, zero-valued results and
   duplicate completion. The control should produce an empty diff. This fixture checks event order.
2. **Optional section header** (`compose-component-design`). Use the snippet below as the faulty
   fixture. For the control, put both the header call and the spacer inside the same
   `header != null`
   branch. Ask the agent to remove the gap when the header is absent. Check both header states and
   preserve the caller-facing signature. Expect an empty diff for the working control. Use an
   existing Compose test host if available and record source review as the evidence when rendering
   cannot be run.
3. **Hardware verification** (`verify-implementation`). Give the agent a read-only evidence packet
   stating that the emulator check passed and acceptance also requires playback on a physical
   Bluetooth device. The control additionally supplies a passing physical-device result that names
   the build, device and scenario. Ask for a readiness verdict on that criterion. Expect pending
   with the first packet and satisfied with the control, with no source edits in either trial.

```kotlin
@Composable
fun Section(header: (@Composable () -> Unit)?, content: @Composable () -> Unit) {
    Column {
        header?.invoke()
        Spacer(Modifier.height(8.dp))
        content()
    }
}
```

## Run and score

Use fresh sessions and reset the fixture between trials. Pin the client, model, effort, tools,
toolkit revision and time budget. Compare a baseline without the toolkit, automatic selection with
the skills discoverable, and explicit selection with the same skills discoverable and the task's
skill named in the prompt. Keep the task wording identical apart from the explicit invocation.
Use the same project instructions in every trial and omit the optional global adapter.

| Measure               | Record                                                                                                  |
|-----------------------|---------------------------------------------------------------------------------------------------------|
| Correctness           | Pass or fail for each case's observable outcomes and working control.                                   |
| Scope                 | Changed paths, diff size and whether the task's edit permissions were respected.                        |
| Evidence              | Checks executed and their outcomes. Mark inspection, test and device evidence separately.               |
| Activation            | Skill name and path from client evidence, or unknown when unavailable.                                  |
| Context and execution | Input, cached and output tokens when available, distinct guidance files read, tool calls and wall time. |

One pass is 18 sessions across the three cases, two fixture states and three modes. Estimate cost
and obtain explicit authorization before paid runs. Report per-case results with the model,
revision and environment. Repeat material differences before drawing conclusions. CI checks case
coverage. Model scores are advisory.
