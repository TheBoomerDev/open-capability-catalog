#!/usr/bin/env python3
"""Average temperature of a brake disc after one stop and after a series, treating it as a single mass."""
import argparse
import math
import sys


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mass", type=float, required=True, help="kilos of the vehicle, loaded")
    p.add_argument("--from", dest="v1", type=float, required=True, help="km/h at the start of each stop")
    p.add_argument("--to", dest="v2", type=float, default=0, help="km/h at the end")
    p.add_argument("--axle-share", type=float, required=True, help="part of the braking on that axle, from 0 to 1")
    p.add_argument("--disc", type=float, required=True, help="kilos of one disc, only the ring that rubs")
    p.add_argument("--disc-share", type=float, default=.9, help="part of the heat that goes into the disc and not the pads")
    p.add_argument("--heat", type=float, default=500, help="specific heat in J/kg K; it rises with temperature in cast iron")
    p.add_argument("--stops", type=int, default=1)
    p.add_argument("--every", type=float, help="seconds between stops")
    p.add_argument("--cooling", type=float, help="time constant of cooling in seconds, measured in a coast-down at that speed")
    p.add_argument("--air", type=float, default=20)
    p.add_argument("--start", type=float, help="temperature of the disc before the first stop")
    p.add_argument("--limit", type=float, help="temperature of the disc not to go over")
    a = p.parse_args()
    if min(a.mass, a.disc, a.heat) <= 0 or not a.v1 > a.v2 >= 0 or not 0 < a.axle_share <= 1 or not 0 < a.disc_share <= 1 or a.stops < 1:
        sys.exit("error: masses are more than zero, the speed goes down and the shares go from 0 to 1")
    if a.stops > 1 and not a.every or a.every is not None and a.every <= 0 or a.cooling is not None and a.cooling <= 0:
        sys.exit("error: for several stops give --every, in seconds, more than zero")
    energy = a.mass * ((a.v1 / 3.6) ** 2 - (a.v2 / 3.6) ** 2) / 2
    one = energy * a.axle_share / 2 * a.disc_share
    rise = one / (a.disc * a.heat)
    keep = math.exp(-a.every / a.cooling) if a.every and a.cooling else 1
    t = a.start if a.start is not None else a.air
    print(f"each stop: {energy / 1000:.0f} kJ in the vehicle, {one / 1000:.0f} kJ in each disc, {rise:.0f} degrees more")
    over, peaks = None, []
    for n in range(1, a.stops + 1):
        if n > 1:
            t = a.air + (t - a.air) * keep
        t += rise
        peaks.append(t)
        if a.limit is not None and t > a.limit and over is None:
            over = n
    show = [n for n in range(1, a.stops + 1) if n in (1, 2, 3, 5, 10, a.stops) or n % 10 == 0]
    print("after stop " + ", ".join(f"{n}: {peaks[n - 1]:.0f}" for n in show) + " C")
    if a.stops > 1:
        print(f"with stops for ever: {a.air + rise / (1 - keep):.0f} C" if keep < 1 else "without cooling (no --cooling): it is the worst case")
    if a.limit is not None:
        print(f"over {a.limit:.0f} C " + (f"at stop {over}" if over else "never in this series"))
    print("It is the average of the disc: the surface goes well above it during the stop. It leaves out drag, slope, engine braking and heat to the hub.")


if __name__ == "__main__":
    main()
