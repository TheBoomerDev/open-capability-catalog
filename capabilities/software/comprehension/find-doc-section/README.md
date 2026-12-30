# Find the section of the documentation

Finds in a folder of documentation, in Markdown or HTML, the sections that speak of something, and prints only the one that is needed. Use it to look something up in a manual, a wiki or the docs of a project without reading whole pages (offline docs search, find a passage, table of contents; singular and plural, with or without accents, and names in code).

```bash
python3 tool.py FOLDER [WORDS…] [--read PAGE#SECTION] [--top N] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py docs rinse the filters` prints:

```text
care.md#rinse-the-filter
    Caring for the coffee machine › Every night › Rinse the filter
    Take the filter out and rinse it under the tap. Never use soap: it leaves a taste that lasts for days.
care.md#error-codes
    Caring for the coffee machine › Error codes
    | E4 | The filters are blocked | Rinse the filter |
setup/install.html#water
    Installing it › Connect the water  [without: rinse]
    Open the tap slowly. The first litre tastes of the `FilterCartridge`: throw it away.
3 of 3 sections. To read one: --read PAGE#SECTION
```

Then `python3 ../tool.py docs --read care.md#rinse-the-filter` prints that section and nothing else. Without words, it lists the pages.

- **Gives:** the sections that speak of it, best first, with the titles above each one and a line of its text. With `--read`, the text of one section, with its code and tables, and what its page says of its version or date.
- **Not for:** finding by meaning, since it looks for the words: try the ones the author would use. Nor for pages that a browser builds with JavaScript, PDF or Word.
- **Keep in mind:** `[without: …]` says which words a section lacks. A section longer than 6,000 characters is cut, and it says so with the names of its parts.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
