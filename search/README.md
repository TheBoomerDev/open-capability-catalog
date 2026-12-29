# Search by meaning

| File | What |
|---|---|
| `encoder.bin`, `pieces.tsv`, `encoder.json` | Small encoder: 32,616 word pieces, one attention layer, 192 dimensions inside and 384 outside |
| `vectors.bin` | One vector per text of the catalogue, found by the digest of the text |
| `background.json` | A thousand unrelated sentences, used to discount texts that resemble everything |

## How it works

1. The query goes through the small encoder. `tools/semantic.py` does it with the standard library alone.
2. It is compared with the purpose of each Capability, in English and in its original language, and with each need in `map/routes.scm`.
3. `score = 0.5 × purpose + best(need, purpose) + 0.3 / position by words`, plus 0.02 for an entry point. A low best score returns nothing; a middling one adds a notice.
4. What is written for the users of one product loses 0.1 when nobody has named the product: asked for “debug an intermittent error”, the general method goes before the one of a library. The product is recognised because the name in front of the identifier is a proper name in its own purpose. The same goes for a narrow trade, such as structuring funds: `narrow` in `map/taxonomy.json` lists by which words it is asked for.
5. With `--said`, the person's own words are searched too: `score = 0.4 × their words + 0.6 × the task`. Each one finds things the other misses.
6. With `--field`, what is out of the domains named loses 0.2. Any value from 0.1 to 0.5 gave the same.
7. A greeting, a pause, a cancellation or a request that only says what not to do returns nothing. `tools/intent.py` recognises them by rule, in English and Spanish.
8. A query that is plainly in another language still returns what it finds, after a line that asks to translate it and gives the command to do so. The program cannot translate, since it has no model: the agent that calls it can. `not_english` recognises it by its small words and its letters: the 60 intentions in Spanish, and none of the 60 in English.
9. If what was said in Spanish finds little by itself, it is searched again with its everyday words in English beside it, from [`map/glossary.json`](../map/glossary.json). It is written by hand, word by word, and used only then: where the search was already sure, adding it changed nothing for the better.
10. What a request says not to do, or quotes to have it translated or corrected, is left out before searching: “translate «cost per portion», without calculating” is a translation. Of eight requests of that kind written outside, in Spanish and Galician, one led first to the method it named, and one still does: a rule cannot see that somebody who asks what is in a dish does not want its cost.

A new or edited text has no vector until someone runs `build_vectors.py`. Meanwhile the small encoder makes one on the fly, with less precision and at about 0.15 s per text and search. The tests allow 20.

## How it was built

The full model is [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) (MIT), in its 8-bit ONNX version. It is not in this repository: it weighs 118 MB and needs libraries. Its digest is in `tools/build_vectors.py`; the copy used came from the npm registry, where two unrelated packages publish the same bytes. It has not been compared with the file its authors publish.

The small encoder learned to give 312,458 texts the vector the full model gives them: sentences from the repositories examined and from Savia, requests written by skill authors, WordNet, Europarl, the Spanish and English parts of STS benchmark, and common words of both languages from `wordfreq`. None of those texts is distributed here, except the sample in `background.json` (WordNet and Europarl). On texts it had not seen, the cosine with the full model is 0.755.

## What was measured

- **Expanding results through the graph made them worse** or left them the same, so relations only serve to navigate.
- **Needs alone did harm.** With a bonus only for the entry points that have needs written down, hits on Savia's intents fell from 58 % to 29 %. Counting each purpose as one more need fixed it.
- **Said only in Spanish**, over the 60 intentions of `tests/data/intentions.json`, the right one came first 43 times and among the first three 49; before the glossary, 38 and 45. With the task in English beside it, 57 and 59: translating still finds more. A dictionary learned from the translated jobs gave the same as the one written by hand, and a table of phrases never helped.
- **It loses little to the full model**: 86 % against 91 % on the everyday queries.

## Limits

- Trained for English and Spanish. Other languages may work worse; they were not measured.
- One person labelled the queries. A search that offers a valid Capability nobody had foreseen counts as a miss.
- It does not always keep quiet. Plain greetings, pauses and cancellations are recognised; an odd question (“which drawer did I leave the keys in?”) may still get a weak suggestion, marked as such.
