---
name: work-in-markets
description: "Prepares work in markets: backtest with honest assumptions, position sizing, measures of market risk, options basics and the order book. Use it for backtest a strategy, market risk, value at risk, options pricing or order book analysis."
---

# Trading desk and market risk

## Backtest you can believe
- Only data that existed at the moment of the decision. Point-in-time, including delisted instruments.
- Costs: commission, spread, slippage, financing, taxes. Modelled, not ignored.
- Out-of-sample kept aside, and few parameters. Every extra parameter buys you a nicer curve and a worse future.
- Report the distribution: worst drawdown, time underwater, concentration of profit in few days.
## Risk
Value at risk says how much you could lose on an ordinary bad day, and nothing about the exceptional one. Pair it with stress scenarios and expected shortfall. Check it: count how many days exceeded the limit against how many it predicted.
## Options
Price depends on spot, strike, time, rate and above all implied volatility. The Greeks say how it changes. Selling options collects a premium and takes on a tail; size it by the loss, not by the premium.
## Order book
Depth, queue and the size that moves the price. Passive and aggressive executions have different costs. Measure execution against arrival price, not against the close.

## Limits

- Recommending an investment, a position or an entry.
- Suggesting that a backtest predicts returns.
- The local protocol and the qualified person prevail over this text.
