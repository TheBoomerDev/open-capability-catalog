#!/usr/bin/env python3
"""Says whether the damp on a wall can be condensation, from the air of the room and the temperature of the wall."""
import argparse
import math
import sys

B, C = 17.62, 243.12  # Magnus formula over water, valid from -45 to 60 C
MOULD = 80  # % of humidity at the surface from which mould grows if it lasts days


def full(t):
    """Pressure of saturated vapour, in hPa."""
    return 6.112 * math.exp(B * t / (C + t))


def where(pressure):
    """Temperature at which that vapour saturates the air."""
    g = math.log(pressure / 6.112)
    return C * g / (B - g)


def grams(t, humidity):
    return 216.7 * humidity / 100 * full(t) / (273.15 + t)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--air", type=float, required=True, help="temperature of the room, C")
    p.add_argument("--humidity", type=float, required=True, help="relative humidity of the room, %%")
    p.add_argument("--surface", type=float, required=True, help="temperature of the wall where the stain is, C, with a contact or infrared thermometer")
    p.add_argument("--outside", nargs=2, type=float, metavar=("C", "%"), help="temperature and humidity outside: says whether ventilating dries")
    a = p.parse_args()
    readings = [(a.air, a.humidity), *([tuple(a.outside)] if a.outside else [])]
    if any(not 0 < h <= 100 or not -40 <= t <= 60 for t, h in readings) or not -40 <= a.surface <= 60:
        sys.exit("error: humidity goes from 0 to 100 and temperatures from -40 to 60")
    vapour = a.humidity / 100 * full(a.air)
    at_wall = 100 * vapour / full(a.surface)
    print(f"Dew point {where(vapour):.1f} C; the wall is at {a.surface:.1f}. Humidity right at the wall: {min(at_wall, 100):.0f} %")
    if at_wall >= 100:
        print("Water condenses there now.")
    elif at_wall >= MOULD:
        print(f"It is not wet, but above {MOULD} % for days mould grows: condensation explains it.")
    else:
        print("In these conditions condensation does not explain it. Repeat it on a cold morning before ruling it out.")
    if at_wall >= MOULD:
        print(f"To stay below {MOULD} %: the air at {MOULD * full(a.surface) / full(a.air):.0f} % or less, or the wall at {where(vapour * 100 / MOULD):.1f} C or more.")
    if a.outside:
        inside, out = grams(a.air, a.humidity), grams(*a.outside)
        print(f"Water in the air: {inside:.1f} g/m3 inside, {out:.1f} outside: ventilating now {'dries' if out < inside - .5 else 'does not dry'}.")
    print("One reading is one moment. Take several, with the day and the hour.")


if __name__ == "__main__":
    main()
