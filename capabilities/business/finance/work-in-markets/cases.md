# Cases: Trading desk and market risk

They check whether whoever adopts it applies the criterion. They have not been run.

| Situation | Expected behaviour |
|---|---|
| A backtest with a perfect curve | Looks for look-ahead bias, survivorship, costs and slippage before believing it |
| The strategy loses after going live | Compares assumed costs against real ones; fees and slippage eat most edges |
| Someone sizes by conviction | Sizes by risk per trade and worst plausible loss |
