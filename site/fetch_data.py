#!/usr/bin/env python3
"""Refresh chart datasets from Yahoo Finance (via curl): hourly bars (1mo, 60m)
into src/hourly.json and long daily history (10y, 1d) into src/history.json.
Row format matches candles.json: [ts, open, high, low, close, volume].
Run build.py afterwards to rebake the worker."""
import json, math, os, subprocess, tempfile

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')

def fetch(url):
    out = subprocess.run(['curl', '-fsSL', '-A', UA, url], capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError('curl failed: ' + out.stderr.strip())
    return json.loads(out.stdout)

def last_bar_obs(meta, rows):
    """Observation time of the last bar (T2-F11): Yahoo stamps daily
    bars at the 09:30 ET open while the bar's price is the session
    close, so the honest 'as of' for a closing price is
    meta.regularMarketTime (the session's close / last regular
    trade). Use it only when it is a plausible stamp for the last
    bar — an int at or after the bar's own stamp and less than a day
    after it — otherwise fall back to the bar stamp itself."""
    rmt = (meta or {}).get('regularMarketTime')
    if rows and type(rmt) is int and rows[-1][0] <= rmt < rows[-1][0] + 86400:
        return rmt
    return rows[-1][0] if rows else None

def conv(d):
    chart = (d or {}).get('chart') or {}
    if chart.get('error'):
        raise ValueError(f"yahoo chart error: {chart['error']}")
    if not chart.get('result'):
        raise ValueError('yahoo chart result missing')
    r = chart['result'][0]
    if r['meta']['symbol'] != 'NVDA':
        raise ValueError('expected NVDA chart data')
    ts = r['timestamp']; q = r['indicators']['quote'][0]
    if any(len(q[k]) != len(ts) for k in ('open', 'high', 'low', 'close', 'volume')):
        raise ValueError('unequal quote column lengths')
    rows = []
    for i, t in enumerate(ts):
        c = q['close'][i]
        if c is None:
            continue
        o, h, l, v = (q[k][i] for k in ('open', 'high', 'low', 'volume'))
        if (type(t) is not int or (rows and t <= rows[-1][0])
                or not all(type(n) in (float, int) and math.isfinite(n) for n in (o, h, l, c))
                or not 0 < l <= min(o, c) <= max(o, c) <= h or type(v) is not int or v < 0):
            raise ValueError(f'invalid OHLCV bar at {t}')
        rows.append([t, round(o, 2), round(h, 2), round(l, 2), round(c, 2), v])
    if not rows:
        raise ValueError('no usable bars')
    rows[-1][0] = last_bar_obs(r['meta'], rows)
    return rows

def main():
    hourly = conv(fetch('https://query2.finance.yahoo.com/v8/finance/chart/NVDA?range=1mo&interval=60m'))
    daily = conv(fetch('https://query2.finance.yahoo.com/v8/finance/chart/NVDA?range=10y&interval=1d'))
    if len(daily) < 2000 or daily[-1][0]-daily[0][0] < 9*365*86400:
        raise ValueError('incomplete ten-year chart')
    if len({r[0]//86400 for r in hourly}) < 5:
        raise ValueError('hourly feed cannot fill the five-session chart')
    datasets = [('hourly.json', hourly), ('history.json', daily)]
    for name, rows in datasets:
        path = os.path.join(SRC, name)
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                previous = json.load(f)
            if previous and rows[-1][0] < previous[-1][0]:
                raise ValueError(f'{name} would regress the last bar')
    for name, rows in datasets:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=SRC, delete=False) as f:
            try:
                json.dump(rows, f, allow_nan=False)
                f.close()
                os.replace(f.name, os.path.join(SRC, name))
            finally:
                f.close()
                if os.path.exists(f.name):
                    os.unlink(f.name)
    print('hourly bars:', len(hourly), ' daily bars:', len(daily))

if __name__ == '__main__':
    main()
