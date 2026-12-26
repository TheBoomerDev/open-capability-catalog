# Check Markdown links

Finds broken relative links, missing images and anchors that lead nowhere in Markdown files, without network. Use it before publishing documentation or after moving files (dead links, broken references, docs check).

```bash
python3 tool.py PATH
```

For the [sample](sample/), `python3 ../tool.py docs` prints:

```text
3 relative links in 2 files, 0 broken
```

- **Gives:** each broken link with its file and line.
- **Not for:** checking web addresses or whether the text is right.
- **Keep in mind:** exit code 1 if something is broken.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
