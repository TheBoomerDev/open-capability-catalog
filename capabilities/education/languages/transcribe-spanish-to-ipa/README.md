# Transcribe Spanish into the phonetic alphabet

Transcribes Spanish text into the International Phonetic Alphabet by rule, with syllables and stress, for central Spain or Latin America, broad or narrow, and lists the words to be checked by hand. Use it for IPA, pronunciation guides, Spanish classes, singing or speech therapy materials.

```bash
python3 tool.py TEXT|FILE [--variety es|la] [--elle] [--narrow]
```

For the [sample](sample/), `python3 ../tool.py text.txt --narrow` prints:

```text
[ˌra.pi.ð̞aˈmen̪.te | el piŋˈɡwi.no kɾuˈθo la θjuˈð̞að̞ β̞a.xo la ˈʝu.β̞ja]
[ˈun ˈrei̯ koŋ ɡiˈta.ra ˈno ˈpa.ɣ̞a los ˈwe.β̞oz ð̞e u.ɾuˈɣ̞wai̯]
[mi ˈpe.ro | pe.ɾo ˈno el de ˈwit.man | ˈla.ð̞ɾa em ˈme.xi.ko]
Variety: centre and north of Spain, with ll and y alike. Narrow, by general rules: it is no recording of anybody.
Check by hand (names, initials, numbers or foreign words): Whitman
```

- **Gives:** transcription by phrases, with syllables and stress; words to be checked by hand.
- **Not for:** accents of a region: it gives the general rule of each variety; foreign words, initials and numbers.
- **Keep in mind:** a missing written accent moves the stress: correct the spelling first.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
