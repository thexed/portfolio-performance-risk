"""Compare an initially equal-weight buy-and-hold portfolio with SPY."""
import argparse
import csv
import hashlib
import io
import math
from datetime import date
from pathlib import Path
from statistics import stdev
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
STOCKS = ("AAPL", "MSFT", "AMZN")
BENCHMARK = "SPY"
TICKERS = (*STOCKS, BENCHMARK)
START = date(2020, 1, 2)
END = date(2022, 12, 30)
SOURCE = "https://raw.githubusercontent.com/Sim2200/portfolio-risk-analytics/main/data/prices.csv"
SOURCE_BLOB = "914f1e6134c750b56d4caf28afd0fa0f2f2e5e98"
SERIES = ("Three-stock portfolio", "SPY benchmark")
COLORS = ("#146d68", "#6656a3")


def read_prices(handle):
    reader = csv.DictReader(handle)
    required = {"Date", *TICKERS}
    if not required.issubset(reader.fieldnames or []):
        raise ValueError("CSV must contain Date, AAPL, MSFT, AMZN and SPY.")
    values = {}
    for row in reader:
        day = date.fromisoformat(row["Date"])
        if not START <= day <= END:
            continue
        if day in values:
            raise ValueError(f"Duplicate price date: {day}")
        prices = [float(row[ticker]) for ticker in TICKERS]
        if not all(math.isfinite(price) and price > 0 for price in prices):
            raise ValueError(f"Invalid adjusted close at {day}")
        values[day] = prices
    days = sorted(values)
    if len(days) != 756 or not days or (days[0], days[-1]) != (START, END):
        raise ValueError("Expected 756 aligned daily closes from 2020-01-02 to 2022-12-30.")
    return days, [values[day] for day in days]


def load_prices(path=None):
    if path is not None:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            return read_prices(handle)
    with urlopen(SOURCE, timeout=30) as response:
        raw = response.read()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if blob != SOURCE_BLOB:
        raise ValueError("The upstream snapshot has changed. Supply the documented source CSV with --input.")
    return read_prices(io.StringIO(raw.decode("utf-8-sig")))


def value_paths(prices):
    initial = prices[0]
    portfolio, spy = [], []
    for apple, microsoft, amazon, benchmark in prices:
        relatives = (apple / initial[0], microsoft / initial[1], amazon / initial[2])
        portfolio.append(math.fsum(relatives) / len(STOCKS))
        spy.append(benchmark / initial[3])
    return portfolio, spy


def drawdown(values):
    peak = values[0]
    path = []
    for value in values:
        peak = max(peak, value)
        path.append(value / peak - 1)
    return path


def metrics(days, values):
    dd = drawdown(values)
    low = min(range(len(dd)), key=dd.__getitem__)
    high = max(range(low + 1), key=values.__getitem__)
    daily = [right / left - 1 for left, right in zip(values, values[1:])]
    return {
        "cumulative_return": values[-1] / values[0] - 1,
        "annualized_volatility": stdev(daily) * math.sqrt(252),
        "maximum_drawdown": dd[low],
        "drawdown_peak": days[high].isoformat(),
        "drawdown_trough": days[low].isoformat(),
    }


def chart(days, paths, title, subtitle, bounds):
    low, high, step = bounds
    width, height = 900, 345
    left, top, plot_width, plot_height = 72, 102, 790, 185
    elapsed = (days[-1] - days[0]).days

    def x(day):
        return left + (day - days[0]).days / elapsed * plot_width

    def y(value):
        return top + (high - value) / (high - low) * plot_height

    elements = []
    count = round((high - low) / step)
    for i in range(count + 1):
        value = low + step * i
        line_y = y(value)
        color = "#879ba7" if abs(value) < 1e-9 else "#dbe7ed"
        elements.append(f'<path d="M{left},{line_y:.2f}h{plot_width}" stroke="{color}"/>')
        elements.append(f'<text x="62" y="{line_y + 4:.2f}" text-anchor="end">{value:.0%}</text>')
    for day,label in ((days[0],"Jan 2020"),(date(2021,1,1),"Jan 2021"),
                      (date(2022,1,1),"Jan 2022"),(days[-1],"Dec 2022")):
        anchor = "start" if day == days[0] else "end" if day == days[-1] else "middle"
        elements.append(f'<text x="{x(day):.2f}" y="312" text-anchor="{anchor}">{label}</text>')
    for title_x, name, color, path in zip((554, 744), SERIES, COLORS, paths):
        points = " ".join(f"{x(day):.2f},{y(value):.2f}" for day, value in zip(days, path))
        elements.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>')
        elements.append(f'<path d="M{title_x},70h20" stroke="{color}" stroke-width="3"/>')
        elements.append(f'<text x="{title_x + 27}" y="74">{name}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title detail">
<title id="title">{title}</title><desc id="detail">{subtitle}</desc>
<style>text{{font:13px system-ui,sans-serif;fill:#334e59}}.title{{font-size:26px;font-weight:700;fill:#183940}}</style>
<rect width="900" height="345" rx="16" fill="#f3f8f8"/>
<text class="title" x="28" y="41">{title}</text>
<text x="28" y="73">{subtitle}</text>
{"".join(elements)}
</svg>
"""


def bounds_for(paths, step):
    low = math.floor(min(0, *(min(path) for path in paths)) / step) * step
    high = math.ceil(max(0, *(max(path) for path in paths)) / step) * step
    return low, max(high, low + step), step


def run(path=None, output=ROOT / "output"):
    days, prices = load_prices(path)
    paths = value_paths(prices)
    results = [metrics(days, values) for values in paths]
    output.mkdir(parents=True, exist_ok=True)
    with (output / "metrics.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["series", *results[0]])
        writer.writeheader()
        writer.writerows(dict(series=name, **record) for name, record in zip(SERIES, results))
    returns = [[value - 1 for value in values] for values in paths]
    declines = [drawdown(values) for values in paths]
    (output / "cumulative-return.svg").write_text(
        chart(days, returns, "Cumulative return", "USD adjusted closes · rebased to Jan 2020", bounds_for(returns, .25)),
        encoding="utf-8",
    )
    (output / "drawdown.svg").write_text(
        chart(days, declines, "Drawdown from prior peak", "Percent below each series’ running high", bounds_for(declines, .10)),
        encoding="utf-8",
    )
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Optional local adjusted-close CSV")
    parser.add_argument("--out", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    for name, result in zip(SERIES, run(args.input, args.out)):
        print(name)
        for field, value in result.items():
            print(f"  {field}: {value:.2%}" if isinstance(value, float) else f"  {field}: {value}")


if __name__ == "__main__":
    main()
