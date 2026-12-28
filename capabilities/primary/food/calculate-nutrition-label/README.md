# Calculate the nutrition declaration of a recipe

Works out the EU nutrition declaration per 100 g from a recipe and its ingredients' specifications: loss in cooking, salt from sodium, energy, rounding, sulphites, order of the list and whether a “reduced” claim is reached. Use it for a nutrition label or table (food labelling, per 100 g, kJ and kcal, allergen sulphites).

```bash
python3 tool.py RECIPE.csv SPECS.csv [--loss PERCENT] [--water INGREDIENT] [--compare NUTRIENT=G]
```

For the [sample](sample/), `python3 ../tool.py recipe.csv specs.csv --loss 10 --water water --compare salt=1.1` prints:

```text
batch 100.00 kg, finished 90.00 kg
per 100 g: energy 335 kJ / 81 kcal
  fat: 5.7 g   (5.719)
  saturates: 0.8 g   (0.778)
  carbohydrate: 5.9 g   (5.869)
  sugars: 5.3 g   (5.264)
  fibre: 1.2 g   (1.221)
  protein: 0.8 g   (0.831)
  salt: 0.88 g   (0.884)
sulphites: 50.0 mg/kg, over 10 (if none is lost)
salt against 1.1: 19.7 % less; “reduced” needs 25 %: NOT reached, at most 0.83 g
order for the list: tomato 62.00 kg, water 10.00 kg, onion 8.00 kg, olive oil 5.00 kg, dried apricot 3.00 kg, sugar 1.20 kg, salt 0.80 kg
added water is 11.1 % of the finished product; up to 5 % it can be left out, except in meat and unprocessed fish
```

- **Gives:** values per 100 g rounded and unrounded, energy, sulphites, order of ingredients, and the claim against its reference.
- **Not for:** deciding allergens and wording: use label-a-food-product; the United States panel, which rounds and counts differently.
- **Keep in mind:** it assumes that only water is lost: fat that drips, frying oil that enters and brine thrown away have to be corrected in the recipe. Erythritol gives no energy, so leave it out of polyols, take 17 kJ and 4 kcal per gram of it off the result, and say so. A sodium figure in the wrong unit can look possible: read the salt with common sense.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
