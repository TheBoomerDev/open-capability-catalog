#!/usr/bin/env python3
"""Cost per portion of a recipe and how many portions the stock gives, with units, waste and prices as they are bought."""
import argparse
import csv
import io
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

UNITS = {"mg": ("g", "0.001"), "g": ("g", "1"), "kg": ("g", "1000"), "oz": ("g", "28.349523125"), "lb": ("g", "453.59237"),
         "ml": ("ml", "1"), "cl": ("ml", "10"), "dl": ("ml", "100"), "l": ("ml", "1000"),
         "unit": ("unit", "1"), "units": ("unit", "1"), "ud": ("unit", "1"), "uds": ("unit", "1"), "dozen": ("unit", "12"), "docena": ("unit", "12")}
WORD = {"g": "weight", "ml": "volume", "unit": "units"}


def number(v, where):
    v = v.strip()
    if re.fullmatch(r"\d+(?:[.,]\d+)?", v):
        return Decimal(v.replace(",", "."))
    raise ValueError(f"{where}: “{v}” is not a number (write 1250.5 or 1250,5, without thousands separators)")


def table(path, needs):
    body = Path(path).read_text("utf-8-sig")
    rows = csv.DictReader(io.StringIO(body, newline=""), delimiter=max(";\t,", key=body.split("\n", 1)[0].count))
    rows.fieldnames = [(h or "").strip().lower() for h in rows.fieldnames or []]
    lack = [n for n in needs if n not in rows.fieldnames]
    if lack:
        raise ValueError(f"{path}: no column {', '.join(lack)}")
    out = []
    for r in rows:
        if None in r or None in r.values():
            raise ValueError(f"{path} line {rows.line_num}: its fields do not match the header; with decimal commas, separate the columns with semicolons")
        out.append((f"{path} line {rows.line_num}", {k: v.strip() for k, v in r.items()}))
    return out


def base(quantity, unit, where):
    if unit.lower() not in UNITS:
        raise ValueError(f"{where}: the unit “{unit}” is not known ({', '.join(UNITS)})")
    kind, by = UNITS[unit.lower()]
    return quantity * Decimal(by), kind


def turn(amount, kind, to, density, name):
    """Between weight and volume only with the density of that ingredient: 300 ml of oil do not weigh 300 g."""
    if kind == to:
        return amount
    if density and {kind, to} == {"g", "ml"}:
        return amount * density if kind == "ml" else amount / density
    raise ValueError(f"{name}: the recipe goes by {WORD[kind]} and it is bought by {WORD[to]}" + ("; add its density, in g per ml, to the column `density`" if {kind, to} == {"g", "ml"} else "; say what one weighs by writing both in the same unit"))


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("recipe", help="CSV: ingredient, quantity, unit, and if there is waste, yield (%% usable once cleaned)")
    a.add_argument("prices", help="CSV: ingredient, price, quantity, unit (what that price buys), and if you have them stock, stock_unit, density")
    a.add_argument("--portions", type=int, required=True, help="portions the recipe gives")
    a.add_argument("--menu-price", metavar="PRICE", help="price it is sold at, without tax, to see what share the food is")
    a = a.parse_args()
    try:
        if a.portions < 1:
            raise ValueError("the recipe gives at least one portion")
        shop = {}
        for where, r in table(a.prices, ("ingredient", "price", "quantity", "unit")):
            if r["ingredient"].casefold() in shop:
                raise ValueError(f"{where}: {r['ingredient']} is repeated")
            shop[r["ingredient"].casefold()] = (where, r)
        total, lines, limits, unknown = Decimal(0), [], [], []
        for where, r in table(a.recipe, ("ingredient", "quantity", "unit")):
            name = r["ingredient"]
            if name.casefold() not in shop:
                raise ValueError(f"{where}: {name} has no price")
            at, p = shop[name.casefold()]
            useful, kind = base(number(r["quantity"], where), r["unit"], where)
            share = number(r["yield"].rstrip("% "), where) if r.get("yield") else Decimal(100)
            if not 0 < share <= 100:
                raise ValueError(f"{where}: the yield goes from 1 to 100")
            bought, sold_by = base(number(p["quantity"], at), p["unit"], at)
            if not bought:
                raise ValueError(f"{at}: the price buys zero")
            density = number(p["density"], at) if p.get("density") else None
            gross = turn(useful * 100 / share, kind, sold_by, density, name)
            cost = gross * number(p["price"], at) / bought
            total += cost
            lines.append((name, cost))
            if p.get("stock"):
                have, unit = base(number(p["stock"], at), p.get("stock_unit") or p["unit"], at)
                if gross:
                    limits.append((turn(have, unit, sold_by, density, name) * a.portions // gross, name))
            else:
                unknown.append(name)
        if not lines:
            raise ValueError(f"{a.recipe}: it has no ingredients")
        sale = number(a.menu_price, "--menu-price") if a.menu_price else None
    except (OSError, ValueError, csv.Error) as e:
        sys.exit(f"error: {e}")
    cents = lambda v, to="0.01": v.quantize(Decimal(to), ROUND_HALF_UP)
    each = total / a.portions
    print(f"{cents(each, '0.001')} per portion, {cents(total)} for {a.portions}")
    for name, cost in sorted(lines, key=lambda x: -x[1]):
        print(f"  {name}: {cents(cost)} ({cents(cost * 100 / total, '1') if total else 0} %)")
    if limits:
        n, name = min(limits)
        print(f"portions from the stock: {n}, limited by {name}" + (f"; the stock of {', '.join(unknown)} is unknown" if unknown else ""))
    if sale:
        print(f"food is {cents(each * 100 / sale, '0.1')} % of {sale}")
    print("Only ingredients: no staff, energy, packaging or tax.")


if __name__ == "__main__":
    main()
