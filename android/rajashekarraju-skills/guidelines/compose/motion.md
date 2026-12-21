# Motion that can be interrupted

Use animate*AsState for a single target and a transition for coordinated properties. AnimatedContent
replaces content. AnimatedVisibility can remove a subtree after exit. Alpha alone can leave content
present and interactive. For drag takeover or explicit cancellation consider Animatable. Keep visual
position and gesture velocity local.

Decide what happens if the target changes during motion, the user returns midway or animations are
disabled. Remove invalid actions immediately even during a visual exit. Do not wait for a decorative
animation before saving data. Reuse product motion tokens. Verify start, mid-transition, reversal
and end with a controlled clock, then check accessibility and focus after removal.
