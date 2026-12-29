# Check that quotes are literal

Checks that each quote of a report, or of data taken from documents, is literally in its source, and says where. Shows what was changed in the ones that are not, and warns if it is a number or a negation. Use it before delivering a report with quotes, or after extracting data with a model (citation check, verbatim, grounding, hallucinated quote).

```bash
python3 tool.py QUOTES SOURCE… [--field NAME] [--in NAME] [--all] [--json] [--strict]
```

For the [sample](sample/), `python3 ../tool.py report.md contract.txt` prints:

```text
4 quotes, 1 sources: 1 literal, 2 altered, 1 absent
1 of fewer than 4 words, not checked

absent  report.md:9  “either party may end the agreement with one month of notice”

altered  report.md:5  “the penalty is 15 % of the price for each week of delay”
  in contract.txt:6: “The penalty is 1.5 % of the price for each week of delay”
  “1.5” became “15”
  it changes a number

altered  report.md:7  “The customer may transfer this agreement to a third party without the written consent of the supplier.”
  in contract.txt:9: “The customer may not transfer this agreement to a third party with- out the written consent of the supplier”
  leaves out “not”
  it changes a negation
```

- **Gives:** each quote as literal, near (only capitals or punctuation), altered, stitched from distant pieces, or absent, with the file, the page and the line.
- **Not for:** saying whether the source supports what the report concludes, or whether the source is right.
- **Keep in mind:** spaces, line breaks, divided words and kinds of quotation mark do not count as changes. An ellipsis splits a quote in pieces, which have to be close and in order. In a report, quotes of fewer than four words are taken for terms and not checked. In data, `--field` names the field with the quote and `--in` the one with its file. Convert a PDF first, with `pdftotext -layout`: the page is kept. With `--strict`, exit code 1 if any is altered, stitched or absent.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
