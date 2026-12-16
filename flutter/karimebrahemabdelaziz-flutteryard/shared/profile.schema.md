# `.flutteryard/profile.md` — schema

The profile is FlutterYard's memory of **this** project. It is written by `flutteryard:onboard`,
committed to the user's repo, and hand-editable. **Every skill reads it before proposing anything.**

It exists so the kit can be opinionated for greenfield code and respectful of brownfield code from
the same set of skills. If the project uses Bloc, FlutterYard teaches Bloc well — it does not nag
about Riverpod.

## Format

A single fenced `yaml` block, followed by free-form notes. Skills parse the block; humans read the notes.

````markdown
# FlutterYard Profile

```yaml
generated: 2026-08-14          # ISO date, set by onboard
flutter: 3.35.2                # from `flutter --version`
dart: 3.9.0
min_sdk: ">=3.9.0 <4.0.0"      # from pubspec.yaml environment.sdk

structure: feature-first        # feature-first | layer-first | unknown
state: riverpod                 # riverpod | bloc | provider | getx | signals | setstate | mixed
routing: go_router              # go_router | auto_route | navigator2 | navigator1
di: riverpod                    # riverpod | get_it | injectable | none
codegen: [freezed, json_serializable, riverpod_generator]   # [] if none
lints: very_good_analysis       # very_good_analysis | flutter_lints | custom | none
melos: false                    # true if melos.yaml present
flavors: [dev, stg, prod]       # [] if none detected

i18n:
  locales: [en, ar]             # what the app actually ships, from l10n.yaml / *.arb / supportedLocales
  rtl: true                     # true if any shipped locale is RTL

widgetbook:
  present: true
  version: 3                    # 3 (@UseCase annotations) | 4 (*.stories.dart) | none
  package: widgetbook_app       # path or package dir hosting the Widgetbook app
  cloud: true                   # widgetbook_cli / Cloud configured in CI
  addons: [theme, viewport, textscale, localization]

design_system:
  source: figma                 # figma | code-only | none
  figma_file: "AbC123..."       # Figma file key, if known
  tokens_path: lib/theme        # where ThemeExtension / token Dart files live
  synced: 2026-08-14            # last flutteryard:design-system sync

test:
  unit: true
  widget: true
  golden: alchemist             # alchemist | golden_toolkit | flutter_test | none
  integration: false            # integration_test package present
  mocks: mocktail               # mocktail | mockito | none

maestro:
  present: false                # .maestro/ flows exist
  mcp: false                    # Maestro MCP server reachable this session
  example_app: example          # dir of the runnable app Maestro drives

baseline:                       # recorded by onboard, refreshed by verification gates
  analyze: clean                # clean | <n> issues
  tests: "142 passed"
  coverage: 61.4

deviations:                     # knowingly different from FlutterYard defaults — never "fixed" unasked
  - "Uses Bloc, not Riverpod. Migration is out of scope."
  - "Goldens are macOS-generated; CI skips them."
```

## Notes

Free text. Anything a new engineer would need to know that the YAML can't express.
````

## Rules for skills

1. **Read it first.** If `.flutteryard/profile.md` is missing, run `flutteryard:onboard` before anything else.
2. **Never contradict `deviations`.** They are the user's explicit overrides. Surfacing "you could migrate to X" once is fine; repeating it is nagging.
3. **`unknown` / `mixed` is a real answer.** Do not guess a value to fill the field. `mixed` means the codebase disagrees with itself — say so and ask before imposing one side.
4. **Treat it as stale after 30 days or an SDK bump.** `session-profile-check.sh` warns; re-run `onboard` to refresh.
5. **Write back only your own fields.** `design-system` owns `design_system.synced`; verification gates own `baseline`. Do not rewrite the whole file.
6. **`i18n.locales` is what Gate 1 renders against.** It is the difference between "the agent noticed the app ships Arabic" and a check that fails when a widget was never rendered in it. Empty means the locale gate reports **SKIPPED with a reason**, never a silent pass.
