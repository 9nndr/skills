# Accessible interaction

Describe a task in user language. Verify that each meaningful action is discoverable, named,
operable and gives distinct feedback. Keep decorative content silent. Avoid duplicate spoken names.
Merge related text where helpful without swallowing an independently actionable child. Expose range,
state, selected and disabled information where relevant.

Check target sizes and overlap, using at least 48 dp for Android touch targets by default. Validate
contrast against actual surfaces, convey errors without relying on color, and allow labels to grow.
Exercise large fonts, long translations, RTL, motion reduction and keyboard traversal. Resolve
localized resources at the UI boundary. Report a failing action with the state and input that
reproduced it. Automated semantics checks alone cannot certify assistive technology behavior.
