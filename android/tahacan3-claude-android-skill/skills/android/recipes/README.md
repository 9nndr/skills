# Feature recipes

Ready, tested code for features most apps need. Each recipe is written against the starter template
(`templates/starter`, created with `scripts/new_app.py`): an `ItemRepository`, an `AppContainer`, screens with one
ViewModel and a stateless `...Content` composable. In another project, map the names to its own classes.

Every recipe was applied to an app made from the starter, built with R8, unit-tested and walked on an emulator.
Each file ends with what was checked and what was not (for example, Google sign-in was not completed end to end).

| Recipe | Adds |
| --- | --- |
| [search-and-filter.md](search-and-filter.md) | A search field over a list that ignores case and accents (Turkish İ/ı included) |
| [swipe-to-delete-undo.md](swipe-to-delete-undo.md) | Swipe a row away, "Undo" in a snackbar, a TalkBack action for the same |
| [bottom-navigation.md](bottom-navigation.md) | Top-level tabs: bottom bar on phones, rail on tablets, state kept per tab |
| [photo-picker.md](photo-picker.md) | A photo per item without any permission, copied into app storage, with a Room migration |
| [daily-reminder.md](daily-reminder.md) | A daily notification at a chosen time that survives reboots and time-zone changes |
| [export-import-csv.md](export-import-csv.md) | Save all items as CSV where the user picks, and read them back |
| [add-a-language.md](add-a-language.md) | A second UI language, the per-app language setting, pseudo-locales to find missed strings |
| [onboarding.md](onboarding.md) | A skippable welcome flow shown once, with pager, dots, and a stored "seen" flag |
| [deep-links.md](deep-links.md) | `myapp://item?id=5` opens a screen, with a checklist of what happens on bad input and web links |
| [widget.md](widget.md) | A Glance home screen widget with the latest items, an add button and refresh after changes |
| [google-sign-in.md](google-sign-in.md) | Optional Google sign-in behind an interface, with its ViewModel, settings block and tests (sheet not run end to end) |
| [hilt-migration.md](hilt-migration.md) | Moving the manual container to Hilt, including the Kotlin 2.5 processor fix |

## How to apply a recipe

1. Read the recipe and the reference it points to.
2. Apply the steps in order; keep names consistent with the project.
3. Run the recipe's tests plus the project's, then walk its "Check on the emulator" list and look at the
   screenshots.
4. If it adds a database column, the migration and its test ship in the same change.
