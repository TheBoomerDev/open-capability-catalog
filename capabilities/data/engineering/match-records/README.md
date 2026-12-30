# Find records of the same person

Finds in one CSV, or between two, the records that are probably the same person, firm or thing when they share no identifier: names with typos, a surname missing, day and month swapped, another telephone. Use it to look for repeated customers, patients, members or suppliers, or to join two lists; it keeps brothers, twins, and a father and son of the same name apart, and leaves the doubtful for somebody to look at (record linkage, entity resolution, deduplication, fuzzy matching).

```bash
python3 tool.py FILE [FILE2] --compare FIELD[:text|date|digits|exact],… --shared FIELD,…|none [--block KEY,…] [--id FIELD] [--groups] [--show] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py members.csv --compare name,surname,birth:date,address,phone:digits --shared surname,address,phone --id member` prints:

```text
21 records; 210 pairs compared of 210
same: 6 pairs in 6 groups; to look at: 3; it reckons that 0.0 of the same are wrong and that 2.4 true ones are outside them
what each field proves, in bits, if it is the same, close or another:
  name: +5.3 / +6.7 / -3.8
  surname: +4.8 / +4.9 / -6.4
  birth: +6.8 / +1.9 / -2.9
  address: +5.2 / +3.8 / -3.5
  phone: +5.2 / +5.4 / -6.1
a	b	chance		name	surname	birth	address	phone
111	116	0.999	same	=	~	=	=	=
115	118	0.999	same	=	~	=	=	=
117	121	0.998	same	~	~	=	=	=
101	109	0.998	same	~	~	=	~	=
103	110	0.998	same	~	~	=	x	~
104	112	0.998	same	=	=	=	=	?
104	105	0.813	look	=	~	x	=	=
105	112	0.782	look	=	~	x	=	?
106	107	0.722	look	x	=	=	=	=
```

`=` is the same, `~` is close, `x` is another one and `?` is empty in one of them. Members 104 and 105 are a father and a son with one name; 106 and 107, twins.

- **Gives:** the pairs taken for the same and the ones to look at, with their chance; how many mistakes it expects; and how much each field proves. `--groups` prints who is with whom, one line for each.
- **Not for:** joining the records or choosing the value that stays: use merge-duplicate-records.
- **`--shared` is not a detail.** Name there what different ones have in common: surname, address and telephone in a family; firm, address and telephone among colleagues; brand and size among products. In a test with 300 invented families, without it each family came out as one person; with it, no two people were joined.
- **`--block`** is needed from about 1,700 records on. Give two or three keys of different fields, as in `birth,phone,surname:4+postcode`, so that a mistake in one does not lose the pair. Up to 1.5 million pairs, in about a minute.
- **Kinds:** `text` ignores accents, capitals and the order of the words; `date` reads the day before the month; `digits` keeps the last nine figures, without country code or zeros in front; `exact` is for codes where one letter changes everything.
- **Keep in mind:** the chances suppose that fields fail one by one. Check a sample by hand before believing them. With few records it is cautious and leaves more to look at.
- **Privacy:** it prints row numbers or your identifiers, not the data. `--show` prints both records side by side: whoever reads the screen reads them too, and so does the model if it is the one that runs it.
- It only reads and uses no network. `python3 tool.py --help` lists its options.

The model is that of Fellegi and Sunter (*A Theory for Record Linkage*, 1969), with the weights learned from the file itself and the rarity of each value. The third class, two who share an address and are not the same, comes from the United States Census Bureau ([Winkler, 1993](https://www.census.gov/library/working-papers/1993/adrm/rr93-12.html)).
