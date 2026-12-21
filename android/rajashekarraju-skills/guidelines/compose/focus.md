# Input traversal

Default to built-in focus behavior. Map the user's path with Tab, Shift+Tab, arrows, D-pad or remote
as applicable. Distinguish navigation history, keyboard focus and screen reader traversal. A focus
requester belongs to the rendered lifetime. Attach it before the focus target and request only at a
meaningful transition.

For a dialog remember a stable origin identity. After dismissal restore the origin if present or
choose a predictable surviving neighbor. For lazy lists ensure the target is composed before
requesting. Avoid stealing focus on recomposition. Test removal, disabled controls, RTL, escape and
return using the applicable input method.
