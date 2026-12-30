#!/usr/bin/env python3
"""Nutrition declaration of a recipe per 100 g of finished product, with the conversion factors and the rounding used in the EU."""
import argparse
import csv
import sys
from decimal import Decimal, ROUND_FLOOR

GRAMS = {"mg": .001, "g": 1, "kg": 1000, "t": 1e6}
SHOWN = ("fat", "saturates", "carbohydrate", "sugars", "fibre", "protein", "salt")
KJ = {"fat": 37, "carbohydrate": 17, "polyols": 10, "fibre": 8, "protein": 17, "acids": 13, "alcohol": 29}
KCAL = {"fat": 9, "carbohydrate": 4, "polyols": 2.4, "fibre": 2, "protein": 4, "acids": 3, "alcohol": 7}
# Regulation (EU) 1047/2012 adds these to “reduced”.
EXTRA = {"saturates": "it also needs saturates and trans fats together 30 % less, and no more trans fats",
         "sugars": "it also needs no more energy than the reference"}


def rows(path, needed):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            r = csv.DictReader(f)
            names = [(n or "").strip().lower() for n in r.fieldnames or []]
            out = [{(k or "").strip().lower(): (v or "").strip() for k, v in x.items() if isinstance(v, (str, type(None)))} for x in r]
    except (OSError, ValueError, csv.Error) as e:
        sys.exit(f"{path}: {e}")
    if missing := [n for n in needed if n not in names]:
        sys.exit(f"{path}: missing column {', '.join(missing)}")
    if not out:
        sys.exit(f"{path}: no rows")
    return out


def number(text, where):
    try:
        v = float(text)
    except ValueError:
        sys.exit(f"{where}: “{text}” is not a number. Write decimals with a point; an unknown value has to be found out, not left as zero")
    if not 0 <= v < 1e12:
        sys.exit(f"{where}: {text} is not possible")
    return v


def rounded(name, v):
    """Commission guidance of 2012. What is under the lowest step can be declared as 0 or “less than”."""
    if name == "salt":
        return "<0.01" if v <= .0125 else f"{v:.2f}" if v < 1 else f"{v:.1f}"
    floor = .1 if name in ("fat", "saturates") else .5
    return f"<{floor}" if v <= floor else f"{v:.1f}" if v < 10 else f"{v:.0f}"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("recipe", help="CSV: ingredient, quantity, unit (g, kg…)")
    p.add_argument("specs", help="CSV per 100 g of ingredient: ingredient, fat, saturates, carbohydrate, sugars, protein, and sodium with sodium_unit (mg or g) or salt; "
                                 "optional fibre, polyols, acids, alcohol, so2_mg_kg (in it, an empty cell is unknown, not zero)")
    p.add_argument("--loss", type=float, default=0, help="percent of the batch lost as water")
    p.add_argument("--water", metavar="INGREDIENT", help="which one is added water: it is listed by what remains of it in the finished product")
    p.add_argument("--compare", action="append", default=[], metavar="NUTRIENT=G", help="value per 100 g of the reference, for a “reduced” claim")
    a = p.parse_args()
    if not 0 <= a.loss < 95:
        p.error("--loss is a percentage of the batch")
    recipe, specs = {}, {}
    for n, x in enumerate(rows(a.recipe, ("ingredient", "quantity", "unit")), 2):
        name, unit = x["ingredient"], x["unit"].lower()
        if unit not in GRAMS:
            sys.exit(f"{a.recipe}, row {n}: unit “{x['unit']}”; weigh it in g or kg")
        if name.lower() in recipe:
            sys.exit(f"{a.recipe}, row {n}: “{name}” is repeated. Is it used twice, or is it a duplicate?")
        recipe[name.lower()] = (name, number(x["quantity"], f"{a.recipe}, row {n}") * GRAMS[unit])
    for n, x in enumerate(rows(a.specs, ("ingredient", "fat", "saturates", "carbohydrate", "sugars", "protein")), 2):
        at, s = f"{a.specs}, row {n}", {}
        for k in ("fat", "saturates", "carbohydrate", "sugars", "protein", "fibre", "polyols", "acids", "alcohol"):
            s[k] = number(x[k], f"{at}, {k}") if k in x and (x[k] or k in ("fat", "saturates", "carbohydrate", "sugars", "protein")) else 0
        # Sulphites are an allergen: an empty cell is unknown, not zero. Without the column they are not looked at.
        s["so2_mg_kg"] = number(x["so2_mg_kg"], f"{at}, so2_mg_kg") if x.get("so2_mg_kg") else None if "so2_mg_kg" in x else 0
        if x.get("sodium"):
            if x.get("sodium_unit", "").lower() not in ("mg", "g"):
                sys.exit(f"{at}: sodium needs sodium_unit, mg or g")
            s["salt"] = number(x["sodium"], at) * GRAMS[x["sodium_unit"].lower()] * 2.5
        elif x.get("salt"):
            s["salt"] = number(x["salt"], at)
        else:
            sys.exit(f"{at}: neither sodium nor salt")
        if s["saturates"] > s["fat"] or s["sugars"] > s["carbohydrate"] or s["polyols"] > s["carbohydrate"]:
            sys.exit(f"{at}: a part is greater than its whole (saturates and fat, sugars or polyols and carbohydrate)")
        # Pure salt has 39.3 g of sodium, which gives 98 g; a little more is rounding.
        if sum(s[k] for k in ("fat", "carbohydrate", "protein", "fibre", "acids", "alcohol", "salt")) > 103:
            sys.exit(f"{at}: more than 100 g in 100 g. Look at the units, sodium first")
        if x["ingredient"].lower() in specs and specs[x["ingredient"].lower()] != s:
            sys.exit(f"{at}: two different specifications for “{x['ingredient']}”")
        specs[x["ingredient"].lower()] = s
    if missing := [recipe[i][0] for i in recipe if i not in specs]:
        sys.exit(f"no specification for: {', '.join(missing)}")
    batch = sum(g for _, g in recipe.values())
    if not batch:
        sys.exit("the recipe weighs nothing")
    done = batch * (1 - a.loss / 100)
    order = {n: g for n, g in recipe.values()}
    if a.water:
        if a.water.lower() not in recipe:
            sys.exit(f"--water: “{a.water}” is not in the recipe")
        name, used = recipe[a.water.lower()]
        order[name] = max(0, used - (batch - done))
    total = {k: sum(g * specs[i][k] / 100 for i, (_, g) in recipe.items()) / done * 100 for k in (*SHOWN, "polyols", "acids", "alcohol")}
    if sum(total[k] for k in ("fat", "carbohydrate", "protein", "fibre", "salt")) > 100:
        sys.exit("more than 100 g of solids in 100 g: the loss does not fit the recipe")
    # Carbohydrate declared includes polyols, which count less.
    parts = {**total, "carbohydrate": total["carbohydrate"] - total["polyols"]}
    print(f"batch {batch / 1000:,.2f} kg, finished {done / 1000:,.2f} kg")
    print(f"per 100 g: energy {sum(parts[k] * KJ[k] for k in KJ):.0f} kJ / {sum(parts[k] * KCAL[k] for k in KCAL):.0f} kcal")
    for k in SHOWN:
        if k != "fibre" or total[k]:
            print(f"  {k}: {rounded(k, total[k])} g   ({total[k]:.3f})")
    so2 = sum(g * specs[i]["so2_mg_kg"] for i, (_, g) in recipe.items() if specs[i]["so2_mg_kg"] is not None) / done
    unknown = [n for i, (n, _) in recipe.items() if specs[i]["so2_mg_kg"] is None]
    if so2 > 10 or so2 and not unknown:
        print(f"sulphites: {so2:.1f} mg/kg, {'over' if so2 > 10 else 'not over'} 10 (if none is lost)")
    if unknown:
        print(f"sulphites: no figure for {', '.join(unknown)}. Find it out; write 0 if there are none")
    for c in a.compare:
        k, _, v = c.partition("=")
        if k not in SHOWN or not v:
            sys.exit(f"--compare: write it as salt=1.6, with one of {', '.join(SHOWN)}")
        ref, need = number(v, "--compare"), 25 if k == "salt" else 30
        if not ref:
            sys.exit("--compare: the reference cannot be zero")
        cut = 100 * (1 - total[k] / ref)
        # Rounded down: whoever keeps to the figure shown keeps to the claim.
        most = (Decimal(repr(ref)) * (100 - need) / 100).quantize(Decimal("0.01"), ROUND_FLOOR)
        print(f"{k} against {ref:g}: {cut:.1f} % less; “reduced” needs {need} %: {'reached' if cut >= need else 'NOT reached'}, at most {most} g")
        if cut >= need and k in EXTRA:
            print(f"  {EXTRA[k]}: not checked")
    print("order for the list: " + ", ".join(f"{n} {g / 1000:,.2f} kg" for n, g in sorted(order.items(), key=lambda x: -x[1])))
    if a.water:
        print(f"added water is {100 * order[name] / done:.1f} % of the finished product; up to 5 % it can be left out, except in meat and unprocessed fish")


if __name__ == "__main__":
    main()
