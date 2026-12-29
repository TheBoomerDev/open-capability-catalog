# Compare the SEO of two versions of a website

Compares two versions of a web page, or of a whole site saved in folders, and says what changes for search engines: a lost canonical address or title, a noindex that slipped in, structured data that broke, languages, links or text that are gone. Use it before or after a deployment, a redesign or a migration (SEO regression, SEO drift).

```bash
python3 tool.py BEFORE AFTER [--drop PERCENT] [--json] [--strict]
```

For the [sample](sample/), `python3 ../tool.py before after` prints:

```text
2 pages compared: 1 critical, 0 warning, 0 note; 1 without differences
critical  oak-chair.html: the canonical address disappears (it was https://shop.example/oak-chair)
```

- **Gives:** one line per difference, as critical, warning or note, and how many pages have none.
- **Not for:** positions, visits or whether the content is good, nor for an audit of a site that has never been saved.
- **Keep in mind:** it reads saved HTML, so a page that is built in the browser has to be saved already built. It does not see redirects, HTTP headers or speed. With folders, pages are paired by name, and `robots.txt` and `sitemap.xml` are compared too if they are there. With `--strict`, exit code 1 if anything is critical.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
