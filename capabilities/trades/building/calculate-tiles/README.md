# Set out and count tiles

Compares three ways of setting out the tiles of a room, says which one leaves no thin cuts, and works out pieces, boxes, grout and adhesive. Use it before buying or laying tiles on a floor or a wall (tile layout, cuts, how many tiles, grout quantity).

```bash
python3 tool.py --room LxW --tile LxW [--joint MM] [--edge MM] [--box M2] [--spare %]
```

For example, `python3 tool.py --room 3.6x2.45 --tile 60x30 --box 1.44` prints:

```text
Room 3.6 x 2.45 m, tile 60 x 30 cm, joint 2 mm, 5 mm free along the walls
Along 3.6 m:
  > whole tile at one wall: 5 whole and 1 cut to 58.0 cm
    tile centred: 5 whole and 2 cut to 28.9 cm
    joint centred: 4 whole and 2 cut to 59.0 cm
Along 2.45 m:
    whole tile at one wall: 8 whole and 1 cut to 2.4 cm  under a third: avoid it
  > tile centred: 7 whole and 2 cut to 16.2 cm
    joint centred: 8 whole and 2 cut to 1.1 cm  under a third: avoid it
Pieces: 54, a whole tile for each cut; with 5 % over, 57 (10.26 m2 for a room of 8.82), 8 boxes
Grout: 1.4 kg with 10 % over. Adhesive: 35 kg at 4 kg/m2; the bag decides
It takes the room as square: measure both diagonals, and put the crooked cut where it is seen least.
```

- **Gives:** cuts of each way of setting out, with the best one marked; pieces, boxes, grout and adhesive.
- **Not for:** rooms that are not rectangular: divide them; diagonal or herringbone patterns.
- **Keep in mind:** it counts a whole tile for each cut. The offcuts sometimes serve for the other side, but do not count on it.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
