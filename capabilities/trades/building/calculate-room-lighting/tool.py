#!/usr/bin/env python3
"""How many luminaires a room needs for a level of light, by the lumen method, and what they draw."""
import argparse
import math
import sys


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--room", required=True, metavar="LxW", help="length and width in metres, as 4.2x3")
    p.add_argument("--lux", type=float, required=True, help="maintained level wanted on the plane of work")
    p.add_argument("--lumens", type=float, required=True, help="lumens that one luminaire gives out")
    p.add_argument("--watts", type=float, help="watts of one luminaire")
    p.add_argument("--height", type=float, default=1.7, help="metres from the luminaire to the plane of work")
    p.add_argument("--use", type=float, help="share of the light that reaches the plane, from 0 to 1, from the table of the maker; left out, it is estimated")
    p.add_argument("--maintenance", type=float, default=.8, help="share left with age and dirt, from 0 to 1")
    a = p.parse_args()
    try:
        l, w = (float(x) for x in a.room.lower().replace(",", ".").split("x"))
    except ValueError:
        sys.exit("error: write the room as 4.2x3")
    if min(l, w, a.lux, a.lumens, a.height) <= 0 or not 0 < a.maintenance <= 1 or a.use is not None and not 0 < a.use <= 1:
        sys.exit("error: measures are more than zero, and the shares go from 0 to 1")
    k = l * w / (a.height * (l + w))
    # Rough curve for direct light and pale walls: small or tall rooms lose more on the walls.
    use = a.use or min(.9, .95 * k / (k + .75))
    need = a.lux * l * w / (use * a.maintenance)
    n = math.ceil(need / a.lumens - 1e-9)
    got = n * a.lumens * use * a.maintenance / (l * w)
    print(f"{n} luminaires of {a.lumens:,.0f} lm: {got:.0f} lux maintained, {got / a.maintenance:.0f} when new")
    print(f"  room {l * w:.1f} m2, room index {k:.2f}, use {use:.2f}{'' if a.use else ' (estimated)'}, maintenance {a.maintenance:.2f}, {need:,.0f} lm in all")
    if a.watts:
        print(f"  {n * a.watts:.0f} W, {n * a.watts / (l * w):.1f} W/m2")
    print("It is an average over the whole room: it says nothing of glare, shadows or evenness. For one desk, light the desk and leave the room lower.")


if __name__ == "__main__":
    main()
