# Plan the cuts of bars and boards by length

Works out how many bars, tubes, profiles or battens to buy and how to cut them, counting what the saw takes and the trim, and says whether fewer is impossible. Use it for carpentry, metalwork, aluminium or plumbing cut lists (cutting stock, kerf, saw, offcuts, waste).

```bash
python3 tool.py LENGTHxQUANTITY… --bar LENGTH [--kerf WIDTH] [--trim LENGTH]
```

For the [sample](sample/), `python3 ../tool.py 600x2 400x2 --bar 1000 --kerf 3` prints:

```text
3 bars of 1000 for 4 pieces: fewer is impossible
  2 × 600   left over 397
  1 × 400 + 400   left over 194
not used as pieces: 1000 of 3000 (33%), saw and trim included. Counts 3 per cut and 0 of trim per bar.
```

- **Gives:** bars needed, cuts of each and what is left over.
- **Not for:** boards cut in two directions; grain, mitres or using up old offcuts.
- **Keep in mind:** it counts one cut between each two pieces, and says what it counted. Add the finishing allowance to the pieces yourself. In large jobs it may not be able to prove the minimum, and it says so.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
