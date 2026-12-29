#!/usr/bin/env python3
"""Height, passes, photos and batteries for photographing an area from a drone with a camera pointing down."""
import argparse
import math
import sys

TURN = 6  # seconds lost in each turn
CEILING = 120  # m, limit of the open category in the European Union


def pair(text):
    a, b = (float(x.replace(",", ".")) for x in text.lower().split("x"))
    if a <= 0 or b <= 0:
        raise ValueError
    return a, b


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--area", type=pair, required=True, help="length x width in metres")
    p.add_argument("--sensor", type=pair, required=True, help="width x height of the sensor, in mm")
    p.add_argument("--image", type=pair, required=True, help="width x height of the photo, in pixels")
    p.add_argument("--focal", type=float, required=True, help="real focal length in mm, not the equivalent")
    p.add_argument("--gsd", type=float, help="cm of ground in each pixel that are wanted: works out the height")
    p.add_argument("--height", type=float, help="height in metres: works out the cm per pixel")
    p.add_argument("--front", type=float, default=75, help="overlap between photos, %% (75)")
    p.add_argument("--side", type=float, default=65, help="overlap between passes, %% (65)")
    p.add_argument("--speed", type=float, default=6, help="m/s (6)")
    p.add_argument("--battery", type=float, default=25, help="real minutes of a battery (25)")
    p.add_argument("--reserve", type=float, default=30, help="%% of battery to come back with (30)")
    a = p.parse_args()
    if (a.gsd is None) == (a.height is None):
        sys.exit("error: give --gsd or --height, one of them")
    if min(a.focal, a.speed, a.battery, a.gsd or a.height) <= 0 or not all(0 <= x < 95 for x in (a.front, a.side, a.reserve)):
        sys.exit("error: sizes have to be greater than zero, and percentages from 0 to 94")
    height = a.height or a.gsd / 100 * a.focal * a.image[0] / a.sensor[0]
    across, along = (s * height / a.focal for s in a.sensor)
    gsd = 100 * across / a.image[0]
    length, width = max(a.area), min(a.area)
    gap, step = across * (1 - a.side / 100), along * (1 - a.front / 100)
    passes, each = math.ceil(width / gap) + 1, math.ceil(length / step) + 1
    seconds = (passes * length + (passes - 1) * gap) / a.speed + (passes - 1) * TURN
    useful = a.battery * (1 - a.reserve / 100)
    print(f"Height {height:.0f} m: {gsd:.1f} cm per pixel, each photo covers {across:.0f} x {along:.0f} m")
    print(f"{passes} passes of {length:g} m, {gap:.0f} m apart; a photo every {step:.0f} m ({step / a.speed:.1f} s at {a.speed:g} m/s)")
    print(f"{passes * each} photos, {seconds / 60:.0f} minutes over the area")
    packs = math.ceil(seconds / 60 / useful)
    print(f"{packs} batter{'y' if packs == 1 else 'ies'}, {useful:.0f} useful minutes in each with {a.reserve:g} % left; carry one more")
    if height > CEILING:
        print(f"Over {CEILING} m: it does not fit in the open category of the European Union. Accept more cm per pixel, or ask for authorisation.")
    print("Going out and back, wind and slopes are not counted. On a slope, the height is over the ground below the drone.")


if __name__ == "__main__":
    main()
