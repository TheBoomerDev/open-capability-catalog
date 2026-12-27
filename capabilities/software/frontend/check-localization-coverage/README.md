# Check the translations of an application

Compares the JSON texts of an application by language against a reference: keys that are missing or empty, variables that were lost, such as the amount, and plural forms each language needs. Use it before releasing a version in several languages (i18n, i18next, localization, missing translations, plurals).

```bash
python3 tool.py FOLDER [--base en] [--only LANGUAGE] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py locales` prints:

```text
gl against en: 4 texts, 0 problems
pl against en: 4 texts, 0 problems
```

- **Gives:** problems by language, with the key.
- **Not for:** judging whether a translation is right; pO, XLIFF, .strings or Android files: convert them to JSON first.
- **Keep in mind:** plurals follow the suffixes of i18next (`_one`, `_other`) and the forms of Unicode CLDR. ICU plurals inside a text are not opened. Exit code 1 if there are problems.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
