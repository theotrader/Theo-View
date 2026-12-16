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

## Try it first (no installation)
Open the **[live demo](https://theotrader.github.io/theo-view/)** in your browser. It runs on synthetic demo data, so it shows the
charts, drawing tools, indicators and script editor, but not your own MetaTrader prices or the screener.

## Install with your own MetaTrader 5 (step by step)
You need: **Windows 10/11**, the **MetaTrader 5** terminal and **Python**. You do **not** need a GitHub account, and you do not have to run `pip`
or `requirements.txt` yourself: the start script installs what it needs.

1. **Download.** On this page click the green **Code** button (top right) → **Download ZIP**. No account is needed.
2. **Unpack.** Open your Downloads folder, right-click the ZIP → **Extract all…** → pick a folder such as Documents. Do not run anything from inside the ZIP, and keep all files together in that one folder.
3. **Python.** Go to https://www.python.org/downloads/, download **Python 3.12** (*Windows installer (64-bit)*) and start it. **Tick "Add python.exe to PATH" before you click Install Now.**
   An existing Python 3.9 – 3.14 (64-bit) is fine, no need to replace it. Python 3.15+ and 32-bit versions do not work with the `MetaTrader5` package; if several versions are installed the start script picks a suitable one. Do not use the Microsoft Store version.
4. **MetaTrader 5.** Install it from your broker or from MetaQuotes and log in. A **demo account** is a safe first choice. Wait until prices are moving, keep the terminal **open** while you use Theo View, and put the symbols you care about in Market Watch (Theo View can also add them for you).
5. **Start.** Double-click **`start-theo-view.bat`** in the unpacked folder. Windows SmartScreen may warn about the file: click **More info → Run anyway** (the file is plain text you can open in Notepad to read). The first start takes longer because it installs two small packages. Keep the black window open; your browser opens by itself, and if it does not, copy the address shown in the black window into your browser.

### How you know it works
You see a chart and a watchlist, there is **no "DEMO DATA" label**, prices move while the market is open, and the price matches the one in MetaTrader 5. At the weekend prices stand still; that is normal.

### Problems?
- **"No suitable Python found":** install Python 3.12 (64-bit) as in step 3, and make sure you ticked *Add python.exe to PATH*.
- **The window says MetaTrader 5 is not connected:** open MetaTrader 5, log in and wait until prices move. If MetaTrader runs as administrator, start `start-theo-view.bat` as administrator too, or start MetaTrader as a normal user.
- **Candle times are off by an hour or more:** see "Known limitations" below (`THEO_TZ`).
- **Port in use:** close other Theo View windows and start again.
- **It still shows DEMO DATA:** MetaTrader is not open or not logged in yet. Wait a moment; Theo View switches by itself.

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
