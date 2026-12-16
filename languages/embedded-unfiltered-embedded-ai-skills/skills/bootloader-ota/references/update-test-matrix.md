# Update interruption and recovery matrix

Use a recoverable bench setup and product-authorized signed fixture images. Capture initial and final slots, bootloader decisions, reset reason, version/confirmation metadata and application data compatibility.

| Interruption or condition | Observe after restart |
| --- | --- |
| Before download or during transfer | Previous version starts, partial artifact remains inactive, and downloader resumes or discards according to policy |
| During final metadata write | Bootloader selects a valid state and reports the artifact disposition |
| Before, during or after activation | Every atomicity boundary yields a permitted image or the specified recovery mode |
| During trial before confirmation | Retry accounting and fallback follow the documented policy and preserve data compatibility |
| During confirmation | Device converges to a permitted state on repeated reboot |
| Wrong signing identity, incompatible target, truncated payload or forbidden version | Image remains ineligible and protected policy is unchanged |
| After data migration, then rollback | Older version reads compatible data, recovers via an approved path, or enters the documented safe state |

Enumerate actual persistent writes from the implementation or trace. Record the cut timing window and repetition count for each transition. Drop simulated-only coverage into L3 and reserve L4 for observed physical cuts on representative boards.
