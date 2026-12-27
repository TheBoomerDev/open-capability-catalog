---
name: model-water-and-crops
description: "Calculates water needs and estimates harvests with climate, soil and satellite data, minding units and assumptions. Use it in irrigation, agronomic studies or teaching (evapotranspiration, FAO-56, AquaCrop, WaPOR, agriculture)."
---

# Model water and crops

## Concepts

- **ETo:** what a reference meadow evaporates and transpires, in mm per day.
- **ETc = Kc × ETo:** what the crop asks for **when well watered**. The coefficient changes with the stage.
- **Irrigation** is another thing: subtract useful rain and soil water, and divide by the efficiency of the system.

1 mm over 1 m² is 1 litre; over 1 hectare, 10 m³. Without an area you cannot go from mm to m³.

## Data

Per series: station, altitude, time zone, unit, **wind height** (the formula wants it at 2 m), measured or estimated, and gaps. Check minimum below maximum, possible radiation, repeated and absent days. Daily rate and monthly total are different things.

## Daily balance

`water today = water yesterday + useful rain + irrigation − ETc − losses`

1. Soil capacity by texture and **root depth** at each stage.
2. Deplete only the fraction the crop tolerates.
3. Under stress the plant transpires less: apply the coefficient or the result overshoots.
4. A day with unknown rain is not a day without rain: carry two balances, with nothing and with the likely maximum, or give the range from there on.
5. Redo a week with another implementation, such as pyfao56, with the same coefficients. If they differ, look at units and area first.
6. Contrast with measured moisture or, at least, with a spade and the plant.

## Models and satellite

- **AquaCrop** simulates a uniform plot of herbaceous crops. There are several versions with **different licences**: check that of the one you use.
- **WaPOR** gives evapotranspiration and production by satellite. Recent data are provisional and later replaced; version 3 changed method: do not simply join it to version 2. Store product, version, download date and stage.
- Mind the scale and conversion factor of each layer. A pixel mixes edges and paths.

## Present

A range, not a figure. Which assumption weighs most: soil, roots, sowing date or efficiency. Which days were estimated. An irrigation recommendation is adjusted by whoever knows the plot, and the water available is limited by the licence.
