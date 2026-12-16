# Contributing

Thanks for helping make phones cleaner and safer! 🧹

## Most useful contributions

1. **New bloat entries** in `skills/clean-your-phone/references/bloat-catalog.md`: package, what it is, type (Ads / Track / Dup / Opt), and any caveat.
2. **New never-remove entries** in `references/never-remove.md`: a package whose removal broke something (say what broke).
3. **Brand-specific setup paths** in `references/connect.md` (Developer options, USB debugging quirks).
4. **Script fixes** in `scripts/` for Android versions or vendors where a command behaves differently.

## Rules

- Mention the **phone model, Android version and vendor skin** you tested on.
- Do **not** paste full scan outputs: they contain personal data. Package names are enough.
- Keep the skill's safety principles: reversible only, explicit approval, "when in doubt, keep".
- Scripts must stay POSIX-friendly bash and pass `bash -n` and `shellcheck`.

## Pull requests

One topic per PR, with a short description of what changed and why.
