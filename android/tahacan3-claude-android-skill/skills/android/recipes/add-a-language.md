# Add a UI language

The starter keeps every text in `res/values/strings.xml`, so a language is one more file plus a few checks. Rules for
locale-sensitive text (upper-casing, dates, sentence building) are in `references/compose-ui.md`.

## 1. Translate

Copy `res/values/strings.xml` to `res/values-tr/strings.xml` (use the language code: `de`, `es`, `pt-rBR`, `zh-rCN`)
and translate every string. Keep names and placeholders (`%d`, `%1$s`) unchanged. `app_name` may stay the same.

Plurals follow the language's own categories, not English "one/other": Turkish uses `one` and `other` like English
but the noun does not change after a number ("2 öğe", not "2 öğeler"); Russian, Polish and Arabic need `few`,
`many` and others. Lint's `MissingQuantity` reports a missing category.

## 2. The per-app language setting

The starter already has `generateLocaleConfig = true` and `res/resources.properties` (`unqualifiedResLocale=en-US`).
With a `values-tr/` folder, Android 13+ lists Turkish under Settings > Apps > the app > Language, with nothing else to
write.

An in-app picker on Android 13+:

```kotlin
fun setAppLanguage(context: Context, tag: String?) {   // "tr", or null for the system language
    context.getSystemService(LocaleManager::class.java).applicationLocales =
        if (tag == null) LocaleList.getEmptyLocaleList() else LocaleList.forLanguageTags(tag)
}
```

The activity restarts with the new language. Below Android 13 this needs AppCompat
(`AppCompatDelegate.setApplicationLocales`, an `AppCompatActivity` and the `AppLocalesMetadataHolderService` in the
manifest); decide whether older phones need the in-app picker or the system language is enough.

## 3. Find what was missed

- Lint `MissingTranslation` (error) and `ExtraTranslation`: run `./gradlew :app:lintDebug`.
- Hard-coded text in Kotlin does not show up in lint. Turn on pseudo-locales for debug builds and switch the
  emulator to "English (XA)": every translated string is shown with accents and 30% longer, so any plain English
  text left is a hard-coded string, and cut-off text shows where layouts are too tight. "AR (XB)" mirrors the layout
  for right-to-left.

  ```kotlin
  buildTypes { debug { isPseudoLocalesEnabled = true } }
  ```

- Text built by concatenation ("Deleted " + title) cannot be translated well. Use one string with a placeholder:
  `<string name="deleted">„%s“ deleted</string>`.

## Check on the emulator

```bash
adb -s emulator-5554 shell cmd locale set-app-locales <package> --locales tr     # Android 13+, this app only
adb -s emulator-5554 shell cmd locale set-app-locales <package> --locales en-XA  # pseudo-locale (debug build)
```

Walk every screen in each language at 320 dp width and the largest font size; look for cut text and English left
behind. Reset with `--locales ""`.
