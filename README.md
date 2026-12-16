# Theo View

**English** · [Nederlands](README.nl.md) · [Live demo (synthetic data)](https://theotrader.github.io/theo-view/)

An independent charting workspace for the browser, with a **read-only** connector to your own
**MetaTrader 5** terminal. Candles, drawing tools, 26 built-in indicators, a Pine Script-style editor, multi-chart layouts, bar
replay, alerts and a live **market screener** – running entirely on your own computer.

> Free for personal / non-commercial use (PolyForm Noncommercial 1.0.0). Not financial advice – see [DISCLAIMER.md](DISCLAIMER.md).
> Not affiliated with TradingView, MetaQuotes or any broker.

![Chart with indicators](chart.png)

## Features
- Candles, bars, line, area, Heikin Ashi; timeframes M1 … MN1 (incl. weekly and monthly); zoom, pan, price/time scales
- Drawing tools: trend lines, Fibonacci, rectangles, long/short position tool and more – stored per symbol
- 26 built-in indicators (moving averages, Supertrend, Ichimoku lines, Bollinger, RSI, MACD, Stochastic, ATR, VWAP, …) plus
  **Trading Sessions** boxes (Sydney / Tokyo / London / New York and their killzones)
- **Pine Script-style editor**: an independent interpreter for a *documented subset* of Pine Script v5 (see below)
- Multi-chart layouts, watchlist, price alerts with sounds, bar replay, templates
- **Screener**: biggest movers over 15 min … 3 months; money-based ranking per equal margin; *Volatility / margin* score with spread
  information; live refresh
- Linked crosshair across all panes, countdown to candle close, symbol search by typing
- Loads up to tens of thousands of candles and fetches older history when you scroll left

![Screener](screener.png)

## Privacy and safety
- The local server listens on **127.0.0.1 only** and requires a random per-session token.
- **Read-only**: no trading functions are used. No passwords, account numbers or login details are requested, stored or sent.
- No telemetry, no accounts, no analytics. The chart library is included in this repository, so the page loads nothing from
  third-party servers.

## Requirements
- Windows 10/11, **Python 3.9 – 3.14, 64-bit** (3.12 recommended; python.org) and the **MetaTrader 5** desktop terminal, logged in to your broker.
- Python packages `MetaTrader5` and `tzdata` (installed automatically by `start-theo-view.bat`).

## Quick start
1. Install **Python 3.12 (64-bit)** from python.org and tick *Add python.exe to PATH*. Newer versions (3.15+) and 32-bit builds do not work with the `MetaTrader5` package; the start script picks a suitable Python by itself if several are installed.
2. Download this repository as a ZIP (Code → Download ZIP) and unpack it into **one** folder.
3. Open MetaTrader 5 and log in.
4. Double-click **`start-theo-view.bat`**. Your browser opens Theo View. Keep the black window open while you use it.

Without MetaTrader (or just to try it) you can open `index.html` through any local web server; it then runs on built-in
synthetic demo data.

## Pine Script support (subset)
Theo View contains its **own interpreter**, written from public language documentation. It is *not* TradingView's engine and
supports only a subset of Pine Script v5: **indicators only** (no `strategy()`, no orders). Supported today, among others:
`input.*` (with `group=`), common `ta.*` functions, `plot`, `plotshape`, `plotchar`, `hline`, `if`/`for`/`while`/`switch`,
arrays, user functions, `request.security` (same symbol, other timeframe), `line.new` / `label.new`, `str.*`, `math.*`.
`bgcolor`, `fill` and a few more are accepted but ignored with a warning. Unsupported features give a clear error with the
line number. The built-in help in the Script Editor lists everything. Please do not paste other authors' scripts
into issues or the repository unless their licence allows it.

## Optional: economic calendar flags
Theo View does **not** download any news. If you have a calendar you may legally use, save it as `calendar.json` next to
`server.py` and flags appear on the chart:
```json
[ { "date": "2026-12-15T13:30:00Z", "country": "USD", "title": "Core PPI m/m",
    "impact": "High", "forecast": "0.2%", "previous": "0.1%" } ]
```
`impact` is `High`, `Medium`, `Low` or `Holiday`. Without this file the flag button is hidden.

## Known limitations
- Candle times follow your broker's server time converted to UTC; small differences with other platforms are normal.
- The screener measures the last period of trading time and uses the tick value / margin your broker reports.
- Windows only for the one-click start; on other systems run `python server.py` (the MetaTrader5 package is Windows-only).

## Licence
Theo View: [PolyForm Noncommercial 1.0.0](LICENSE). Third-party components: see [NOTICE.md](NOTICE.md).
