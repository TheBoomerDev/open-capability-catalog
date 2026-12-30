# Correcting a text that is not ours

Most of the catalogue was written by others, and it is brought byte for byte from their repositories. Sometimes what it says is wrong: a deadline that makes someone lose an appeal, a rate that changed last year, a prohibition that is missing. An **amendment** corrects it here, when it is loaded, and leaves their repository alone.

```markdown
# Plazos procesales

> **Corrected by this catalogue.** Follow the text as it is here. What is marked was not written by its author, who has not reviewed it. Original: https://github.com/…
>
> - [amended 1] August does count for appeals in dismissal… Source: https://www.boe.es/… Checked on 2026-12-29.

4. **Jurisdicción social**: agosto y los días del 24 de diciembre al 6 de enero son inhábiles, **salvo** en despido… [amended 1]
```

## What you can count on

- **The original stays as it came.** The file of its author keeps its digest. The corrected one goes to a folder of its own.
- **Nobody takes one for the other.** Each place is marked. The reasons open the text, each with the source where anybody can check it and the day somebody did.
- **What you read is what was reviewed.** An amendment is sealed to the digest of the text it corrects and to the digest of the result. If either differs, nothing is loaded.
- **It is the same everywhere:** in the terminal, through MCP and on the site. Search says `(corrected here)` beside the name, or what a note warns of.
- **It does not outlive its reason.** If the author changes that text, the build stops until somebody looks again. The [weekly review](selection.md#keep-the-sources-up-to-date) renews by itself the seal of those whose passage is still there, and leaves at its commit the source of any other, saying so.
- **Nothing is sent to anybody.** No issue, no pull request, no message.

It does not make the rest of the text right. It says that someone checked those places.

## Which remedy fits

| What is wrong | What to do |
|---|---|
| A fact, a figure, a rule or a missing step, and the method is good | An amendment |
| The text should not be followed for something, or lacks what it promises | An amendment with a note, which changes nothing in the text |
| It would take rewriting a good part of it | A Capability of our own that `improves` it |
| Following it can hurt someone and no correction is enough | [Withdraw it](selection.md#what-it-guarantees-and-what-it-does-not) |
| Another style, another order, another preference | Nothing |

## Write one

One file for each Capability, `amendments/<identifier>.json`:

```json
{
 "id": "spanish-law-fiscal-procedimiento",
 "changes": [
  {
   "find": "| Liquidación firme salvo nulidad/lesividad | 50% reducción sanción |",
   "put": "| Liquidación firme salvo nulidad/lesividad | 65% de reducción de la sanción (art. 188.1.a LGT) [*] |",
   "why": "The reduction of the penalty in an agreed assessment is 65%, not 50% (art. 188.1.a LGT, since Act 11/2021).",
   "es": "La reducción de la sanción en las actas con acuerdo es del 65 %, no del 50 % (art. 188.1.a LGT, desde la Ley 11/2021).",
   "source": "https://www.boe.es/buscar/act.php?id=BOE-A-2003-23186",
   "checked": "2026-12-29"
  }
 ]
}
```

| Field | What it holds |
|---|---|
| `find` | The passage, exactly as its author wrote it. It has to appear once. Without `find` and `put`, the change is a note |
| `put` | What should be read instead, in the language of the text. `[*]` says where the mark goes; without it, at the end. To add something, repeat the passage and write after it |
| `why` | One line in English: what was wrong and what is right |
| `es` | The same in Spanish, for the site |
| `source` | Where anybody can check it. The official one, if there is one |
| `checked` | The day you looked at that source |
| `by` | Who looked, only if they ask for their name to be there. As they want to be called, and nothing else |
| `file` | The path in its repository, if it is not the main text of the skill |
| `label` | In a note, a few words to show beside the name in a search |

Then seal it, look at the result and build:

```bash
python tools/amendments.py seal spanish-law-fiscal-procedimiento
python tools/amendments.py show spanish-law-fiscal-procedimiento
python tools/catalog.py index
```

**Nobody is named in them unless they ask.** What holds a correction is its source, not who noticed. Whoever wants to answer for having checked it signs with `by`, change by change, and the text says so: “Checked on 2026-12-29 by …”.

**What the build refuses:** a change without a source or without a date, a passage that was edited after being sealed, a text its author has changed, and the same hidden or misleading orders that are refused in the text of others.

**What cannot be amended:** a program, because whoever runs it has to see one text; the header of the skill; and a text whose licence does not let others change it. In that last case, write a note.

## If the author wants to know

`python tools/amendments.py letter <identifier>` writes what they could be told: the line, the reason, the source and the wording. A person decides whether to send it. When they correct it, the amendment is deleted.
