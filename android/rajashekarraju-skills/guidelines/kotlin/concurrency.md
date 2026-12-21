# Lifetimes and delivery

MUST identify the owner of a job, the owner of resources and the destination of failures. A suspend
call should normally finish or cancel with its caller. Awaiting a job launched in someone else's
scope does not transfer ownership. Work that should survive navigation needs a longer-lived owner, a
stop path and an observable outcome. Keep blocking work off the main thread, inject testable
dispatchers or clocks where useful, and close registrations on cancellation.

## Select by failure mode

| Contract                             | Starting point                       | Check                                                |
|--------------------------------------|--------------------------------------|------------------------------------------------------|
| Current, renderable value            | StateFlow                            | Equality and conflation may hide intermediate values |
| Active observers each need an update | SharedFlow                           | Replay and absence of subscribers                    |
| One receiver per item                | Channel                              | Cancellation after receipt can lose work             |
| Action must remain pending           | Identified state with acknowledgment | Retry and duplicate handling                         |
| Every measurement matters            | Durable ordered storage              | Backpressure, gaps and recovery                      |

Conflating slider preference writes can be reasonable if only the last value matters. Never infer
that every source event was saved from the latest screen snapshot. Choose sharing and buffering from
the observer lifetime and explicitly describe overflow. Use eager work only for an independent
reason.

## Recovery

Serialize conflicting writers or use atomic updates without side effects in retryable transforms.
Reject stale asynchronous results by request identity at the write boundary. Do not turn
cancellation into a business failure. Narrow error catches and preserve cancellation in broad
handlers. Bound cleanup work. Test a late result, duplicate callback, consumer gap, partial failure
and teardown with controlled scheduling.
