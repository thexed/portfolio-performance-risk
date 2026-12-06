# Portfolio Performance & Risk

How did an initially equal-weight portfolio of **Apple (AAPL), Microsoft (MSFT), and Amazon (AMZN)** compare with the **SPDR S&P 500 ETF Trust (SPY)** from January 2, 2020 through December 30, 2022?

**The stock portfolio outperformed SPY by 16.09 percentage points, with higher volatility and a deeper maximum drawdown.** Both series use 756 aligned daily adjusted closes in USD.

| Metric | Three-stock portfolio | SPY |
|---|---:|---:|
| Cumulative return | +39.57% | +23.49% |
| Annualized volatility | 33.00% | 25.00% |
| Maximum drawdown | −36.42% | −33.72% |
| Peak → trough | Dec 10, 2021 → Dec 28, 2022 | Feb 19 → Mar 23, 2020 |

![Cumulative return of the stock portfolio and SPY from 2020 through 2022](output/cumulative-return.svg)

The worst drawdowns occurred in different periods. The three-stock portfolio's largest peak-to-trough decline ended in December 2022. SPY's largest decline in this sample ended in March 2020.

![Drawdown below each series’ prior peak from 2020 through 2022](output/drawdown.svg)

## Method

- **Portfolio construction** — One third of initial capital per stock at the first close, with fractional holdings and no subsequent rebalancing. Weights drift as the stocks move.
- **Benchmark** — SPY is evaluated across the same dates and currency. Both paths start at 1.
- **Cumulative return** — Ending value divided by starting value, minus one.
- **Annualized volatility** — Sample standard deviation of 755 simple daily returns, multiplied by √252.
- **Maximum drawdown** — Most negative daily value relative to the running high. The peak and trough dates refer to each series separately.

The companies and period were selected retrospectively. Results depend on that choice and omit trading costs and investor taxes. Adjusted closes are used as a proxy for reinvested total returns.

## Data and reproducibility

The price source is the [public portfolio-risk-analytics snapshot](https://github.com/Sim2200/portfolio-risk-analytics/blob/main/data/prices.csv), documented as Yahoo Finance adjusted closes collected with yfinance. The downloader checks the upstream Git blob fingerprint before using it. The repository publishes derived results and charts.

Run the analysis using Python 3.9+ and an internet connection:

```bash
python analyze.py
```

For offline use, download the documented CSV separately and pass it to `python analyze.py --input data/prices.csv`. The input needs the `Date`, `AAPL`, `MSFT`, `AMZN` and `SPY` columns and full date coverage. The [Jupyter notebook](portfolio-analysis.ipynb) uses the same calculation code. The [metrics CSV](output/metrics.csv) contains full-precision results.

## CV entry

*Benchmarked a three-stock buy-and-hold portfolio against SPY in Python using 756 aligned trading days, comparing cumulative return, annualized volatility, and maximum drawdown.*
