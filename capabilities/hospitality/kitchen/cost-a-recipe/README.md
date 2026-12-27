# Cost a recipe and count portions

Works out what each portion of a dish costs from the recipe and the prices of the suppliers, with waste and changes of unit from kilos to grams, and how many portions the stock gives. Use it for menus, catering and pastry (recipe costing, food cost, yield, plate cost).

```bash
python3 tool.py RECIPE PRICES --portions N [--menu-price PRICE]
```

For the [sample](sample/), `python3 ../tool.py croquettes.csv prices.csv --portions 10 --menu-price 8` prints:

```text
0.824 per portion, 8.24 for 10
  ham: 4.69 (57 %)
  oil: 0.99 (12 %)
  butter: 0.98 (12 %)
  milk: 0.90 (11 %)
  egg: 0.60 (7 %)
  flour: 0.08 (1 %)
portions from the stock: 40, limited by ham
food is 10.3 % of 8
Only ingredients: no staff, energy, packaging or tax.
```

- **Gives:** cost per portion and by ingredient, portions possible and share of the price.
- **Not for:** setting the price of the menu; allergens or nutrition.
- **Keep in mind:** it does not turn millilitres into grams without the density of that ingredient. Prices without the VAT that is recovered. With decimal commas, separate the columns with semicolons.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
