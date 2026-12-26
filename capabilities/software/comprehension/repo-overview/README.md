# Repository overview

Lists what a repository is made of without reading it: languages, files and lines, project manifests, largest files and folders. Use it to count lines of code per language or to get your bearings in an unknown codebase (loc, cloc, tokei, inventory).

```bash
python3 tool.py FOLDER [--top N]
```

For the [sample](sample/), `python3 ../tool.py project` prints:

```text
5 files, 9 lines in known languages
  Python: 5 lines, 1 files
  TypeScript: 2 lines, 1 files
  JSON: 1 lines, 1 files
  Markdown: 1 lines, 1 files
other: LICENSE 1
manifests: package.json
folders: (top) 7, web/ 2
largest: app.py 5, web/index.ts 2, README.md 1, package.json 1
```

- **Gives:** languages with files and lines, manifests, largest files and folders.
- **Not for:** understanding what the code does.
- **Keep in mind:** lines count blanks and comments.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
