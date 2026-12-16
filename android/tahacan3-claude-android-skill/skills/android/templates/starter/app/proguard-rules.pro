# App-specific keep rules. Room, Navigation and kotlinx.serialization ship their own rules.
# Add a rule here only for something R8 cannot see: a class or resource looked up by name or by reflection.
# Build and walk the release variant after every change that touches such code (references/release-build-and-r8.md).
