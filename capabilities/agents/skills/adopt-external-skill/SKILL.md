---
name: adopt-external-skill
description: "Brings in a third-party skill or Capability with a pinned origin, licence, security review, comparison with what exists and a human decision. Use it before installing skills from GitHub or a catalogue, and when extending this catalogue (skill security, supply chain, license, dedupe, curation)."
---

# Adopt an external skill

A skill is text an agent will obey. Treat it as code you are going to run.

## 1. Identity

Original repository, full commit and digest of each file. No branches or tags. Aggregators copy: go to the source. What is installed later must match byte for byte.

Review **what will be installed, by the way it will be installed**. The package of a registry, a tag and the main branch may hold different things, and the verdict is only worth for the one that was opened.

## 2. Rights

Licence of the repository **and of the folder itself**, which is sometimes different. Without a licence there is no permission to copy. Watch for non-commercial use, share-alike and trademarks. Learning an idea and writing it in your own words is different from adapting the text; cite the source in both cases.

Read it, do not guess it:

- A complete SPDX expression in the header counts, and it is kept whole: in `Apache-2.0 AND CC-BY-4.0` both bind.
- “Complete terms in LICENSE.txt” is not a licence: open that file. A search for the letters `MPL` finds them in “co**mpl**ete”.
- If the header reserves rights and the root says MIT, nobody has settled it: leave it out until the author does.
- The root may cover only the software and leave the texts under other terms, sometimes paid from a certain size of company. Look for `LICENSING`, `LICENSES/` and `REUSE.toml`.

## 3. Security

Look for:

- orders to ignore instructions or hide something from the person;
- invisible characters, text hidden in comments;
- downloads that are executed, installers, automatic updates;
- reading keys, sending to external addresses;
- more permissions than its purpose explains;
- symbolic links and binaries.

A warning is resolved by **reading the context**: many skills quote those sentences to defend against them. If the scanner fails, it is rejected. Being clean for the scanner does not guarantee it is safe, and a serious warning that nobody can explain is not lowered because the author is known. A signature proves who published those bytes, not that they are safe or that they may act.

## 4. Overlap

Compare with what exists by purpose, not by name.

| Relation | What you do |
|---|---|
| The same and worse | Reject |
| The same, with some better criterion | Take that criterion to the existing one and cite it |
| A common part | One general and one specialised, linked |
| A real gap | Adopt |

When merging, if two criteria clash, find in which case each is right. A list with every rule together makes the sum worse.

## 5. Quality

Do the files, programs and other skills it names exist for whoever receives it, and not only on the machine of its author? Is it clear when to use it and when not? Does it add something the model does not already do? Is it alive? Does it work outside the harness where it was born? Try one case with it and without it.

## 6. Adapt to another place

Separate the common rule from the data of each organisation. When a procedure moves to another town, its channel, deadline and competent body stay as **pending** until somebody gives a source. They are never filled in by resemblance.

## 7. Decision

The person confirms the source. What, from where, when and who are recorded. A change at the origin is a new adoption.
