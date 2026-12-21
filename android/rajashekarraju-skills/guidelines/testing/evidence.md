# Evidence and release readiness

Match claim to check. Run inexpensive relevant checks first. Exercise observable behavior through
the narrowest suitable boundary, adding integration when ownership crosses layers. Prefer fakes and
deterministic clocks. Record the failure before a fix or explain equivalent regression evidence. A
no-change control catches gratuitous rewrites.

| Claim                                   | Minimum useful evidence                                          |
|-----------------------------------------|------------------------------------------------------------------|
| A stale callback cannot overwrite state | Controlled out-of-order delivery and assertion on final state    |
| Persistence survives restart            | Reopen after writing and exercise failure or migration           |
| Android permission behavior             | Relevant runtime, dismissal, recreation and return from settings |
| Hardware capability                     | Specific physical configuration and observed result              |
| Release excludes simulation             | Inspect the actual packaged artifact and production wiring       |

Inspect local build instructions and toolchain compatibility. Use supported wrapper, checksum and
catalog. Prefer existing formatting and static checks. Run broader checks if shared impact is
uncertain. Report skipped or undiscovered tests separately. Capture revision, variant and artifact
identity for consequential claims. A later rebuild invalidates earlier artifact-specific evidence.

Before release confirm dependency changes and licenses, migration and recovery, private data
handling, packaging, installation and rollback. Exclude credentials and sensitive logs from reports.
Keep publishing separately authorized. Model evaluations and external link health are advisory.
