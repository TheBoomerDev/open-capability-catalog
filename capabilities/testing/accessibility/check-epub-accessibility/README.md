# Check an e-book and its accessibility

Opens an EPUB and separates what is broken in the file, what hinders reading it with a screen reader and what a person has to decide: missing files, dead links, images without description, headings that jump, pages without language, tables without headers and undeclared accessibility metadata. Use it before distributing an e-book (EPUB, epubcheck, WCAG, digital book).

```bash
python3 tool.py BOOK [--limit N]
```

For the [sample](sample/), `python3 ../tool.py book` prints:

```text
EPUB 3.0, 2 pages, 2 in reading order: 0 faults in the file, 0 barriers to reading, 1 things to decide
a person decides: the book does not declare accessibilitySummary: whoever knows it has to fill them in, not a program
It does not replace EPUBCheck and Ace, nor listening to a chapter with a screen reader.
```

- **Gives:** faults, barriers and decisions, each with its page.
- **Not for:** judging whether a description is good, or the contrast and layout; pDF files.
- **Keep in mind:** a clean result is not a certificate. Where they can be installed, [EPUBCheck](https://github.com/w3c/epubcheck) settles conformity and [Ace](https://github.com/daisy/ace) more barriers; then somebody listens to a chapter. Exit code 1 if there are faults or barriers.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
