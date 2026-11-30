#!/usr/bin/env python3
"""Build dist/worker.js from src/: bake page.html + candle datasets into the worker template."""
import hashlib, json, os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dist')

def load(name):
    with open(os.path.join(SRC, name), encoding='utf-8') as f:
        return f.read()

def main():
    w = load('worker.js')
    w = w.replace('__PAGE__', json.dumps(load('page.html')))
    w = w.replace('__CANDLES__', load('candles.json').strip())
    w = w.replace('__HOURLY__', load('hourly.json').strip())
    w = w.replace('__HISTORY__', load('history.json').strip())
    research = json.loads(load('research.json'))
    w = w.replace('__RESEARCH__', json.dumps(research, separators=(',', ':'), allow_nan=False))
    # Ingest auth: only the SHA-256 hex digest of the ingest token is baked
    # in, never the token itself. No token file at build time -> empty digest
    # -> the built worker answers /api/ingest with 503 "ingest disabled".
    ingest_sha256 = ''
    token_path = os.path.expanduser('~/.config/stocks-ingest-token')
    if os.path.exists(token_path):
        with open(token_path, encoding='utf-8') as f:
            token = f.read().strip()
        if token:
            ingest_sha256 = hashlib.sha256(token.encode('utf-8')).hexdigest()
    w = w.replace('__INGEST_SHA256__', ingest_sha256)
    assert '__PAGE__' not in w and '__CANDLES__' not in w and '__HOURLY__' not in w and '__HISTORY__' not in w and '__RESEARCH__' not in w and '__INGEST_SHA256__' not in w
    os.makedirs(DIST, exist_ok=True)
    with open(os.path.join(DIST, 'worker.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(w)
    print('built dist/worker.js', len(w.encode('utf-8')), 'bytes')

if __name__ == '__main__':
    main()
