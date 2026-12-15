#!/usr/bin/env python3
"""
Theo View - local MetaTrader 5 data server (READ-ONLY).

* Listens on 127.0.0.1 only (never on your network).
* Connects to the MetaTrader 5 terminal that is already running and logged in.
  It does not ask for, store or send any login, password or broker credential.
* Uses only market-data functions of the official MetaTrader5 Python package.
  It contains no trading functions at all (no orders, no positions).
"""
import os, sys, json, time, secrets, threading, webbrowser, datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

VERSION = "1.0.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("THEO_PORT", "8765"))
TOKEN = secrets.token_urlsafe(24)
LOCK = threading.RLock()          # the MT5 package is not guaranteed thread-safe
MAX_BARS = 100000

try:
    import MetaTrader5 as mt5
    MT5_ERR = None
except Exception as e:            # package missing or not importable
    mt5 = None
    MT5_ERR = "The Python package 'MetaTrader5' is not installed (%s)" % e

try:
    from zoneinfo import ZoneInfo
    NY = ZoneInfo("America/New_York")
except Exception:
    NY = None

TZ_MODE = os.environ.get("THEO_TZ", "auto").strip()  # auto | +2 | -3 | 0 ...

# ---------- broker server time -> UTC ----------
def server_to_utc(s):
    """MT5 bar times are 'broker server time' written as if it were UTC.
    Most forex brokers (incl. the usual setup) use New York close = 17:00 server time,
    i.e. UTC+2 in winter and UTC+3 in summer (US daylight saving). That is what 'auto' assumes.
    If your broker is different, start with THEO_TZ=+3 (fixed hours) - see README."""
    if TZ_MODE not in ("auto", ""):
        try:
            return int(s - float(TZ_MODE) * 3600)
        except ValueError:
            pass
    if NY is None:
        return int(s - 2 * 3600)
    guess = datetime.datetime.fromtimestamp(s - 3 * 3600, tz=datetime.timezone.utc).astimezone(NY)
    off = guess.utcoffset().total_seconds() + 7 * 3600
    return int(s - off)

def utc_to_server(u):
    if TZ_MODE not in ("auto", ""):
        try:
            return int(u + float(TZ_MODE) * 3600)
        except ValueError:
            pass
    if NY is None:
        return int(u + 2 * 3600)
    off = datetime.datetime.fromtimestamp(u, tz=datetime.timezone.utc).astimezone(NY).utcoffset().total_seconds() + 7 * 3600
    return int(u + off)

# ---------- MT5 connection ----------
class State:
    connected = False
    error = None
    company = ""
    server = ""
    terminal = ""
    tried = 0.0

S = State()
TF = {}
TF_SECS = {"M1": 60, "M5": 300, "M15": 900, "M30": 1800, "H1": 3600, "H4": 14400, "D1": 86400, "W1": 604800, "MN1": 2592000}
if mt5:
    TF = {"M1": mt5.TIMEFRAME_M1, "M5": mt5.TIMEFRAME_M5, "M15": mt5.TIMEFRAME_M15, "M30": mt5.TIMEFRAME_M30,
          "H1": mt5.TIMEFRAME_H1, "H4": mt5.TIMEFRAME_H4, "D1": mt5.TIMEFRAME_D1,
          "W1": getattr(mt5, "TIMEFRAME_W1", None), "MN1": getattr(mt5, "TIMEFRAME_MN1", None)}
    TF = {k: v for k, v in TF.items() if v is not None}

def connect(force=False):
    """Attach to the running, logged-in terminal. Returns True when usable."""
    with LOCK:
        if mt5 is None:
            S.connected, S.error = False, MT5_ERR
            return False
        if S.connected and not force:
            return True
        if time.time() - S.tried < 2 and not force:
            return False
        S.tried = time.time()
        try:
            ok = mt5.initialize()          # no path/login/password: use the terminal that is running
        except Exception as e:
            ok, err = False, str(e)
        else:
            err = None if ok else str(mt5.last_error())
        if not ok:
            S.connected = False
            S.error = "Could not attach to MetaTrader 5. Open MetaTrader 5 and log in to your account. (%s)" % err
            return False
        ti = mt5.terminal_info()
        if ti is None or not getattr(ti, "connected", True):
            S.connected = False
            S.error = "MetaTrader 5 is open but not connected to the broker. Check your login / internet connection in the terminal."
            return False
        S.connected, S.error = True, None
        S.company = getattr(ti, "company", "") or ""
        S.terminal = getattr(ti, "name", "") or ""
        try:
            ai = mt5.account_info()
            S.server = getattr(ai, "server", "") or ""     # server NAME only, never the account number
        except Exception:
            S.server = ""
        return True

def lost():
    S.connected = False

# ---------- API ----------
def api_status():
    ok = connect()
    out = {"version": VERSION, "mt5": ok, "installed": mt5 is not None, "readonly": True,
           "error": None if ok else S.error, "tfs": list(TF.keys()),
           "company": S.company if ok else "", "server": S.server if ok else "", "terminal": S.terminal if ok else "",
           "tzMode": TZ_MODE}
    if ok:
        out["clock"] = clock_check()
    return out

def clock_check():
    """Compare a fresh tick with the computer clock to see if the server-time assumption looks right."""
    try:
        with LOCK:
            for name in ("XAUUSD", "EURUSD", "GBPUSD", "USDJPY"):
                t = mt5.symbol_info_tick(name)
                if t is not None and getattr(t, "time", 0):
                    delta = time.time() - server_to_utc(t.time)
                    if abs(delta) < 300:
                        return {"status": "ok", "symbol": name, "deltaSec": int(delta)}
                    if abs(delta) < 14 * 3600 and abs(delta - round(delta / 3600) * 3600) < 300:
                        return {"status": "check", "symbol": name, "deltaSec": int(delta),
                                "note": "Candle times may be off by about %d hour(s). If so, set THEO_TZ (see README)." % round(delta / 3600)}
                    return {"status": "unknown", "note": "Market looks closed, so the time offset could not be verified."}
    except Exception:
        pass
    return {"status": "unknown", "note": "Could not verify the time offset."}

def api_symbols():
    if not connect():
        return None
    with LOCK:
        res = mt5.symbols_get()
    if res is None:
        lost()
        return None
    out = []
    for s in res:
        out.append({"n": s.name, "d": getattr(s, "description", "") or "", "p": getattr(s, "path", "") or "",
                    "g": int(getattr(s, "digits", 5)), "v": 1 if getattr(s, "visible", False) else 0})
    return out

def ensure_symbol(sym):
    info = mt5.symbol_info(sym)
    if info is None:
        return None
    if not info.visible:
        mt5.symbol_select(sym, True)       # adds it to Market Watch so the terminal serves its data
    return info

def api_bars(sym, tf, count, pos=0, before=0):
    if not connect():
        return None, "MetaTrader 5 is not connected"
    if tf not in TF:
        return None, "Unsupported timeframe"
    count = max(1, min(count, MAX_BARS))
    pos = max(0, pos)                      # skip the newest `pos` bars (used to load older history on demand)
    with LOCK:
        info = ensure_symbol(sym)
        if info is None:
            return None, "Unknown symbol"
        rates = None
        for attempt in range(4 if pos == 0 else 10):   # first request / older history can return nothing while the terminal downloads it from the broker
            rates = None
            if pos > 0 and before > 0 and hasattr(mt5, "copy_rates_range"):
                # older history: ask the terminal's history database by date (it can reach further back than the chart-bar limit)
                try:
                    secs = TF_SECS.get(tf, 900)
                    t1 = datetime.datetime.fromtimestamp(utc_to_server(before - 1), tz=datetime.timezone.utc)
                    t0 = datetime.datetime.fromtimestamp(utc_to_server(before - int(count * secs * 1.7)), tz=datetime.timezone.utc)
                    rr = mt5.copy_rates_range(sym, TF[tf], t0, t1)
                    if rr is not None and len(rr):
                        rates = rr[-count:]
                except Exception as e:
                    print(" (copy_rates_range failed: %s)" % e)
            if rates is None or not len(rates):
                rates = mt5.copy_rates_from_pos(sym, TF[tf], pos, count)
            if rates is not None and len(rates):
                break
            time.sleep(0.4 if pos == 0 else 1.0)
    if rates is None or not len(rates):
        if pos > 0:
            print(" older history %s %s: asked pos=%d before=%d -> MetaTrader 5 returned nothing (%s)" % (sym, tf, pos, before, mt5.last_error()))
        return {"symbol": sym, "tf": tf, "digits": int(info.digits), "bars": [], "raw": 0, "pos": pos}, None
    rows = rates.tolist() if hasattr(rates, "tolist") else list(rates)
    bars = []
    last = -1
    for r in rows:
        t = server_to_utc(r[0])
        if t <= last:          # safety: the chart needs strictly increasing times (can only happen around clock changes)
            continue
        last = t
        bars.append([t, r[1], r[2], r[3], r[4], r[5]])
    if pos > 0:
        print(" older history %s %s: asked pos=%d before=%d -> %d bars" % (sym, tf, pos, before, len(bars)))
    return {"symbol": sym, "tf": tf, "digits": int(info.digits), "bars": bars, "raw": len(rows), "pos": pos}, None

_prev = {}
def api_quotes(names):
    if not connect():
        return None
    out = []
    now = time.time()
    with LOCK:
        for n in names[:200]:
            t = mt5.symbol_info_tick(n)
            if t is None:
                continue
            pc = _prev.get(n)
            if pc is None or now - pc[0] > 60:
                r = mt5.copy_rates_from_pos(n, TF["D1"], 0, 2)
                rows = (r.tolist() if hasattr(r, "tolist") else list(r)) if r is not None else []
                prevclose = rows[0][4] if len(rows) == 2 else None
                pc = _prev[n] = (now, prevclose)
            out.append({"s": n, "b": t.bid, "a": t.ask, "t": server_to_utc(t.time) if t.time else 0, "pc": pc[1]})
    return out

# ---------- screener (read-only: only reads prices + symbol specs) ----------
SCR = {"map": {}, "fin": 0, "id": 0, "running": False, "done": 0, "total": 0, "rows": [], "period": 0, "all": 0, "cur": "", "err": ""}

def _scr_tf(period):
    if period <= 4 * 3600: return "M5"
    if period <= 2 * 86400: return "M15"
    if period <= 14 * 86400: return "H1"
    if period <= 100 * 86400: return "H4"
    return "D1"

_MG = {}
def _scr_margin(name, price):
    """Margin (account currency) needed for 1.0 lot. Pure calculation by the terminal, no order is placed."""
    c = _MG.get(name)
    if c and time.time() - c[0] < 900:
        return c[1]
    v = None
    try:
        v = mt5.order_calc_margin(mt5.ORDER_TYPE_BUY, name, 1.0, price)
    except Exception:
        v = None
    _MG[name] = (time.time(), float(v) if v else None)
    return _MG[name][1]

def _scr_one(s, period, tfk):
    """Change over the last `period` of trading time for one symbol, or None. Fast path = ONE terminal call."""
    tf = TF[tfk]
    utc = datetime.timezone.utc
    now_s = utc_to_server(int(time.time()))
    rr = mt5.copy_rates_range(s.name, tf, datetime.datetime.fromtimestamp(now_s - period, tz=utc), datetime.datetime.fromtimestamp(now_s + 3600, tz=utc))
    if rr is None or not len(rr):
        # market closed right now (weekend / break): take the last `period` of trading time instead
        r0 = mt5.copy_rates_from_pos(s.name, tf, 0, 1)
        if r0 is None or not len(r0):
            return None
        lastT = int(r0[0][0])
        if server_to_utc(lastT) < time.time() - 7 * 86400:
            return None                        # dead / not trading
        rr = mt5.copy_rates_range(s.name, tf, datetime.datetime.fromtimestamp(lastT - period, tz=utc), datetime.datetime.fromtimestamp(lastT + 1, tz=utc))
        if rr is None or not len(rr):
            return None
    ref, last = float(rr[0][1]), float(rr[-1][4])
    if ref <= 0:
        return None
    ts = float(getattr(s, "trade_tick_size", 0) or 0)
    tv = float(getattr(s, "trade_tick_value", 0) or 0)
    pl = ((last - ref) / ts * tv) if ts > 0 and tv > 0 else None      # profit of a LONG of 1.0 lot, in account currency
    spp = float(getattr(s, "spread", 0) or 0) * float(getattr(s, "point", 0) or 0)       # spread in price units
    spl = (spp / ts * tv) if ts > 0 and tv > 0 else None                                  # spread cost per 1.0 lot, account currency
    return {"n": s.name, "d": getattr(s, "description", "") or "", "p": getattr(s, "path", "") or "", "g": int(getattr(s, "digits", 5)),
            "ref": ref, "last": last, "pct": (last / ref - 1) * 100, "pl": pl, "mg": _scr_margin(s.name, last), "spl": spl,
            "vmin": float(getattr(s, "volume_min", 0) or 0), "t": server_to_utc(int(rr[-1][0]))}

def _scr_worker(jid, period, allsyms):
    try:
        if not connect():
            SCR["err"] = "MetaTrader 5 is not connected"; SCR["running"] = False; return
        with LOCK:
            res = mt5.symbols_get()
            ai = mt5.account_info()
        SCR["cur"] = getattr(ai, "currency", "") or ""
        syms = [x for x in (res or []) if (allsyms or getattr(x, "visible", False)) and getattr(x, "trade_mode", 4) != 0]
        SCR["total"] = len(syms)
        tfk = _scr_tf(period)
        for x in syms:
            if SCR["id"] != jid:
                return                          # a newer scan replaced this one
            row = None
            try:
                with LOCK:
                    was = bool(getattr(x, "visible", False))
                    if not was:
                        mt5.symbol_select(x.name, True)
                    try:
                        row = _scr_one(x, period, tfk)
                    finally:
                        if not was:
                            mt5.symbol_select(x.name, False)     # put Market Watch back the way it was
            except Exception as e:
                print(" (screener %s: %s)" % (x.name, e))
            if SCR["id"] != jid:
                return
            if row:
                SCR["map"][row["n"]] = row            # replaced in place, so the list never goes blank while refreshing
            SCR["done"] += 1
    except Exception as e:
        SCR["err"] = str(e)
    finally:
        if SCR["id"] == jid:
            SCR["running"] = False
            SCR["fin"] = time.time()

def api_screener(period, allsyms, restart):
    changed = (SCR["period"], SCR["all"]) != (period, allsyms) or SCR["id"] == 0
    every = 40 if allsyms else 6                 # live refresh: Market Watch every ~6 s, all symbols every ~40 s
    if changed or restart or (not SCR["running"] and time.time() - SCR.get("fin", 0) > every):
        if changed:
            SCR["map"] = {}
        SCR.update({"id": SCR["id"] + 1, "running": True, "done": 0, "total": 0, "period": period, "all": allsyms, "err": ""})
        threading.Thread(target=_scr_worker, args=(SCR["id"], period, allsyms), daemon=True).start()
    return {"running": SCR["running"], "done": SCR["done"], "total": SCR["total"], "rows": list(SCR["map"].values()), "cur": SCR["cur"], "err": SCR["err"], "period": SCR["period"], "all": SCR["all"], "t": int(time.time())}

# ---------- HTTP ----------
class H(BaseHTTPRequestHandler):
    server_version = "TheoView/" + VERSION
    def log_message(self, *a): pass

    def _host_ok(self):
        h = (self.headers.get("Host") or "").split(":")[0].lower()
        return h in ("127.0.0.1", "localhost")

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, separators=(",", ":"))
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        t0 = time.time()
        try:
            res = self.route()
        except Exception as e:                      # a real problem talking to MetaTrader 5
            lost()
            res = (500, {"error": "server error: %s" % e}, None)
        try:                                        # the browser may already have left (page reload, timeout): ignore
            code, body, ctype = res
            if ctype:
                self._send(code, body, ctype)
            else:
                self._send(code, body)
        except (ConnectionError, OSError):
            pass
        dt = time.time() - t0
        if dt > 3:
            print(" (slow request: %s took %.1f s)" % (self.path.split("&count")[0][:80], dt))

    def route(self):
        if not self._host_ok():
            return (403, {"error": "forbidden host"}, None)
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/vendor/lightweight-charts.standalone.production.js":
            with open(os.path.join(HERE, "vendor", "lightweight-charts.standalone.production.js"), "r", encoding="utf-8") as f:
                return (200, f.read(), "application/javascript; charset=utf-8")
        if u.path in ("/", "/index.html"):
            with open(os.path.join(HERE, "index.html"), "r", encoding="utf-8") as f:
                html = f.read()
            inj = '<script>window.THEO_TOKEN=%s;</script>' % json.dumps(TOKEN)
            html = html.replace("<head>", "<head>" + inj, 1)
            return (200, html, "text/html; charset=utf-8")
        if not u.path.startswith("/api/"):
            return (404, {"error": "not found"}, None)
        if self.headers.get("X-Theo-Token") != TOKEN:
            return (403, {"error": "bad token"}, None)
        if u.path == "/api/status":
            return (200, api_status(), None)
        if u.path == "/api/symbols":
            r = api_symbols()
            return (200, r, None) if r is not None else (503, {"error": S.error or "not connected"}, None)
        if u.path == "/api/bars":
            sym = (q.get("symbol") or [""])[0]
            tf = (q.get("tf") or ["M15"])[0]
            try:
                count = int((q.get("count") or ["20000"])[0])
            except ValueError:
                count = 20000
            try:
                pos = int((q.get("pos") or ["0"])[0])
            except ValueError:
                pos = 0
            try:
                before = int((q.get("before") or ["0"])[0])
            except ValueError:
                before = 0
            r, err = api_bars(sym, tf, count, pos, before)
            if err:
                return (404 if err.startswith("Unknown") else 503, {"error": err}, None)
            return (200, r, None)
        if u.path == "/api/news":
            news_reload()
            return (200, {"on": NEWS["mtime"] > 0, "events": NEWS["events"], "updated": NEWS["updated"], "error": NEWS["error"]}, None)
        if u.path == "/api/screener":
            try:
                per = max(300, min(int((q.get("period") or ["86400"])[0]), 400 * 86400))
            except ValueError:
                per = 86400
            return (200, api_screener(per, 1 if (q.get("all") or ["0"])[0] == "1" else 0, (q.get("restart") or ["0"])[0] == "1"), None)
        if u.path == "/api/quotes":
            names = [x for x in (q.get("symbols") or [""])[0].split(",") if x]
            r = api_quotes(names)
            return (200, r, None) if r is not None else (503, {"error": S.error or "not connected"}, None)
        return (404, {"error": "not found"}, None)

class Srv(ThreadingHTTPServer):
    daemon_threads = True
    def handle_error(self, request, client_address):
        et = sys.exc_info()[0]
        if et is not None and issubclass(et, (ConnectionError, OSError)):
            return                                   # browser closed a connection: harmless, stay quiet
        super().handle_error(request, client_address)

# ---------- Economic calendar (optional, bring your own) ----------
# Theo View does NOT download any news by itself. If you have a calendar you are allowed to use, save it as
# "calendar.json" next to this file (format: see README) and the flags appear. Without that file the flag button is hidden.
NEWS_FILE = os.path.join(HERE, "calendar.json")
NEWS = {"events": [], "updated": 0, "error": None, "mtime": 0}

def _parse_news(raw):
    out = []
    for e in raw:
        try:
            d = datetime.datetime.fromisoformat(str(e.get("date")).replace("Z", "+00:00"))
            if d.tzinfo is None:
                d = d.replace(tzinfo=datetime.timezone.utc)
            out.append({"t": int(d.timestamp()), "cur": str(e.get("country") or "")[:4], "title": str(e.get("title") or "")[:120],
                        "impact": str(e.get("impact") or ""), "forecast": e.get("forecast") or "", "previous": e.get("previous") or ""})
        except Exception:
            continue
    out.sort(key=lambda x: x["t"])
    return out

def news_reload():
    try:
        m = os.path.getmtime(NEWS_FILE)
    except OSError:
        NEWS.update(events=[], updated=0, error=None, mtime=0)
        return
    if m == NEWS["mtime"]:
        return
    try:
        with open(NEWS_FILE, "r", encoding="utf-8") as f:
            ev = _parse_news(json.load(f))
        NEWS.update(events=ev, updated=int(m), error=None, mtime=m)
    except Exception as ex:
        NEWS.update(events=[], error="calendar.json could not be read (%s)" % ex, mtime=m)

def main():
    print("=" * 60)
    print(" Theo View - MetaTrader 5 data server  (v%s, read-only)" % VERSION)
    print("=" * 60)
    if mt5 is None:
        print(" !", MT5_ERR)
    srv = None
    port = PORT
    for p in range(PORT, PORT + 11):
        try:
            srv = Srv(("127.0.0.1", p), H)
            port = p
            break
        except OSError:
            continue
    if srv is None:
        print(" Could not open a port. Close other copies of Theo View and try again.")
        sys.exit(1)
    if connect(True):
        print(" Connected to MetaTrader 5: %s %s" % (S.company, ("(" + S.server + ")") if S.server else ""))
    else:
        print(" MetaTrader 5 not connected yet:", S.error)
        print(" Open MetaTrader 5 and log in. Theo View keeps retrying.")
    url = "http://127.0.0.1:%d/" % port
    print("\n Theo View versie: " + VERSION)
    print(" Draait vanuit de map: " + HERE)
    try:
        print(" index.html is van: " + time.strftime("%d-%m %H:%M", time.localtime(os.path.getmtime(os.path.join(HERE, "index.html")))))
    except Exception:
        pass
    print("\n Theo View is running at:  " + url)
    print(" Keep this window open while you use Theo View. Close it (or press Ctrl+C) to stop.\n")
    if not os.environ.get("THEO_NOBROWSER"):
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            if mt5:
                mt5.shutdown()
        except Exception:
            pass

if __name__ == "__main__":
    main()
