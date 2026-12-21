# Android runtime and data

Default to a ViewModel for screen-level business and lifecycle decisions. The route collects state
with lifecycle awareness, owns platform launchers and forwards interactions. Keep long-lived
sessions independent of screen visibility. Never restore a permission grant or active hardware
session from a saved preference. Recheck live capabilities after resume. A dismissed prompt is
insufficient evidence of permanent denial.

## Navigation and recovery

Use minimal typed keys, validate external links and let the host own navigation. Test two entries of
the same destination with different arguments. Preserve each owner's identity on recreation and
clear popped scopes. Verify Back, deep links and process restoration separately. Evaluate Navigation
3 for new Compose work. Preserve a functioning existing stack.

## Storage and connectivity

Use one appropriate DataStore owner per file for small settings. Prefer Room for relational history
and partial updates. Serialize conflicting writes and distinguish transient failure, corruption and
empty data. Preserve recoverable input. Test migration from actual previous formats, failed writes,
retries, startup edits and reopening. Persist critical history incrementally. Define retention,
deletion and backup or transfer eligibility per data class.

Keep credentials and payloads out of logs. Minimize permissions, validate untrusted inputs and use
secure transport. Set network timeouts and bound retries. Retry non-idempotent work only with an
explicit deduplication strategy. Define freshness and offline policy per product. Document
unresolved release constraints on real target devices.
