#!/usr/bin/env python3
"""Sets out the tiles of a rectangular room so that no thin cuts are left, and counts what has to be bought."""
import argparse
import math
import sys

DENSITY = 1.6  # kg of cement grout per litre of joint


def pair(text):
    a, b = (float(x.replace(",", ".")) for x in text.lower().split("x"))
    if a <= 0 or b <= 0:
        raise ValueError
    return a, b


def ways(room, tile, joint):
    """[(how it starts, whole tiles, cuts, width of the cut)] along one direction, in mm. With no cut, its width is the tile."""
    step, out = tile + joint, []
    whole = math.floor((room + joint) / step)
    out.append(("whole tile at one wall", whole, room - whole * step, 1))
    if room >= tile:
        side = math.floor((room - tile) / 2 / step)
        out.append(("tile centred", 1 + 2 * side, (room - tile) / 2 - side * step - joint, 2))
        side = math.floor((room + joint) / 2 / step)
        out.append(("joint centred", 2 * side, (room - joint) / 2 - side * step, 2))
    return [(how, n, 0, tile) if cut < 1 else (how, n, cuts, cut) for how, n, cut, cuts in out]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--room", type=pair, required=True, help="length x width in metres, for example 3.6x2.45")
    p.add_argument("--tile", type=pair, required=True, help="length x width in cm, for example 60x30; the first one goes along the first of the room")
    p.add_argument("--joint", type=float, default=2, help="width of the joint in mm (2)")
    p.add_argument("--thickness", type=float, default=9, help="of the tile, in mm: depth of the joint (9)")
    p.add_argument("--edge", type=float, default=5, help="gap left along the walls, hidden by the skirting, in mm (5); 0 for a wall")
    p.add_argument("--spare", type=float, default=5, help="percentage over the pieces counted, for breakages and repairs (5)")
    p.add_argument("--box", type=float, help="square metres in a box")
    p.add_argument("--adhesive", type=float, default=4, help="kg per square metre, from the bag (4)")
    a = p.parse_args()
    if min(a.joint, a.thickness) <= 0 or min(a.spare, a.adhesive, a.edge) < 0 or (a.box is not None and a.box <= 0):
        sys.exit("error: sizes have to be greater than zero")
    pieces = 1
    print(f"Room {a.room[0]:g} x {a.room[1]:g} m, tile {a.tile[0]:g} x {a.tile[1]:g} cm, joint {a.joint:g} mm, {a.edge:g} mm free along the walls")
    for room, tile in zip(a.room, a.tile):
        options = ways(room * 1000 - 2 * a.edge, tile * 10, a.joint)
        # From half a tile on, a cut looks well: then the fewer, the better.
        best = max(options, key=lambda x: (min(round(x[3]), tile * 5), -x[2], -x[1]))
        print(f"Along {room:g} m:")
        for x in options:
            how, whole, cuts, cut = x
            thin = "  under a third: avoid it" if cuts and cut < tile * 10 / 3 else ""
            text = f"{whole} whole" + (f" and {cuts} cut to {cut / 10:.1f} cm" if cuts else ", no cuts")
            print(f"  {'>' if x is best else ' '} {how}: {text}{thin}")
        pieces *= best[1] + best[2]
    area, one = a.room[0] * a.room[1], a.tile[0] * a.tile[1] / 1e4
    need = math.ceil(pieces * (1 + a.spare / 100))
    line = f"Pieces: {pieces}, a whole tile for each cut; with {a.spare:g} % over, {need} ({need * one:.2f} m2 for a room of {area:.2f})"
    if a.box:
        line += f", {math.ceil(need * one / a.box - 1e-9)} boxes"
    print(line)
    long, wide = (x * 10 for x in a.tile)
    grout = area * (long + wide) / (long * wide) * a.joint * a.thickness * DENSITY
    print(f"Grout: {grout * 1.1:.1f} kg with 10 % over. Adhesive: {area * a.adhesive:.0f} kg at {a.adhesive:g} kg/m2; the bag decides")
    print("It takes the room as square: measure both diagonals, and put the crooked cut where it is seen least.")


if __name__ == "__main__":
    main()
