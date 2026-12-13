# commodity-vol-targeting

Volatility targeting sizes every position by the inverse of its forecast volatility, usually an EWMA. Does a better
volatility forecast (GJR-GARCH, or jump GARCH with a separate jump channel) make a better commodity portfolio?

**Answer: no. The better forecasts make the trend portfolio worse, because they are fast, not because they are
wrong.** For long-only commodities no forecast beats not timing volatility at all. Use fast, jump-aware forecasts for
risk limits and stress monitoring, and size trend positions with a slow estimator.

## Key results

33 commodity futures, time-series momentum (trend) and long-only portfolios targeting volatility per market, out of
sample January 1995 to July 2026; weekly rebalancing and net of costs unless stated.

| Measure | Result |
|---|---|
| Forecast loss (QLIKE), GARCH family against a 60-day EWMA | 2-7 % lower, DM t 4.8 to 7 |
| Trend portfolio, net Sharpe: 60-day EWMA / GARCH family | **0.64** / 0.58 (Ledoit-Wolf p ≈ 0.01), turnover +40 % |
| Trend Sharpe across EWMA half-lives | peaks at 42-63 days |
| Long-only Sharpe: static, no timing / timed by any forecast | **0.31** / 0.25-0.29 |
| Downside volatility as the sizing forecast (QLIKE 2.8 % worse at one day) | trend 0.66 → 0.70 (daily, p = 0.04); long-only 0.29 → 0.34 (p = 0.004) |

With weekly or monthly rebalancing the GARCH forecasts lower the gross Sharpe ratio too, so it is not only a cost
effect: they weigh today's shock like an EWMA with a 10-14 day half-life, and an EWMA that fast does exactly as badly.
The jump models do hit the risk target best in the weeks after the 450 large shocks studied. Downside sizing gains
through higher skewness, not lower drawdowns: it partly forecasts returns, which a loss on variance misses.

## How it was done

- **Forecasts:** seven, from a static no-timing baseline and EWMAs to GJR-GARCH and jump GARCH models from
  [commodity-aftershocks](https://github.com/piotr-malysz/commodity-aftershocks), walk-forward with exact multi-day
  forecasts; the downside forecast was added after the first results.
- **Portfolios:** trend (12-month sign) and long-only, rebalanced daily, weekly or monthly, with costs and rolls.
- **Tests:** QLIKE and Diebold-Mariano for accuracy; Ledoit-Wolf, bootstrap and HAC tests of Sharpe differences;
  risk-target tracking after shocks.

## More

- [DETAILS.md](DETAILS.md): literature, data, design, every result with figures, what it means for a portfolio
  manager, limitations, options and module map
- `results/summary.md`: all tables, with the CSV files next to it

## Quick start

```bash
pip install -e .                      # or pip install -r requirements-lock.txt for the tested versions
vtarget download                      # pinned data, SHA-256 checked
vtarget forecast                      # walk-forward forecasts 1995-2026 (about 20 min on 2 cores)
vtarget evaluate                      # forecast scores, shocks, portfolios, tests, figures, results/summary.md
pytest
```

## Data and licence

Daily excess-return indices of first generic futures for 33 commodities from Artur Sepp's
[TrendFollowingSystems](https://github.com/ArturSepp/TrendFollowingSystems), downloaded at run time from a pinned
commit, checked against a SHA-256 hash and not redistributed. Costs are stylized (one rate, twelve rolls a year).
Code: MIT.
