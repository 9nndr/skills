# Exception context checks

- Use the applicable ARM architecture documentation, core manual and exact MCU manual. Confirm which fault status and address registers exist before reading them. Fault address evidence requires a corresponding valid indication where the core implements one.
- Separate exception-entry state captured at the first handler instruction from the handler's current C stack and registers. Stacking or unstacking errors, invalid memory and corrupt exception return make a candidate frame uncertain.
- Verify that symbol addresses correspond to the running boot slot and image ID. Adjust for an actual relocation or XIP mapping only after gathering the linker and loader evidence. Inspect optimized disassembly and inlining when a line lookup is ambiguous.
- Report exception escalation and any simultaneous status bits together with capture ordering. Check prior fault activity and sticky status. Avoid diagnosing a stale status bit as the current failure.
- Keep crash capture bounded to agreed memory regions and nonblocking operations. Copy minimal state into preallocated memory when the platform can do so reliably. During an active exception, peripheral I/O and persistent writes can fault or hang.
