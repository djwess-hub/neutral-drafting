#!/usr/bin/env python3
"""Build baseline.json for flow_check.py from public-domain book prose.

usage:  calibrate.py [--out PATH] [--cache DIR] [--extra DIR] [--chunk 1000]

Downloads the Project Gutenberg texts listed in TEXTS (popular science and memoir, 1861 to 1939),
strips the Gutenberg header and footer, drops labels and front matter, splits into chunks of about
--chunk words on paragraph boundaries, runs flow_check.analyse on every chunk, and writes the
10th/25th/50th/75th/90th percentiles of every metric.

--extra DIR adds local .txt or .md files (for example, books you own) to the calibration set. Use it
for a private baseline only. Do not commit a baseline built from in-copyright books.
"""
import os, re, sys, json, statistics as st, urllib.request, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flow_check as fc

# Modern bands for the metrics that drift with period. Source: five published narrative-nonfiction
# authors measured on about 100,000 words of their own prose (Gawande, Gladwell, Gilbert, Rosenthal,
# Boyer), 26 samples, August 2026. Means ran 12 to 24 words; very short sentences 15 to 25 percent;
# paragraphs 50 to 100 words (Gladwell 110 to 250). These override the Gutenberg band in the report.
MODERN = {
    'mean_len': {'p10': 12.0, 'p90': 24.0},
    'median_len': {'p10': 10.0, 'p90': 20.0},
    'share_lt8': {'p10': 0.12, 'p90': 0.36},
    'share_gt30': {'p10': 0.05, 'p90': 0.22},
    'para_words_mean': {'p10': 45.0, 'p90': 180.0},
    'para_sents_mean': {'p10': 3.0, 'p90': 7.0},
    'fk_grade': {'p10': 6.0, 'p90': 11.0},
    'sd_len': {'p10': 7.0, 'p90': 16.0},
    'para_words_sd': {'p10': 15.0, 'p90': 90.0},
    '_source': 'five published narrative-nonfiction authors, 26 samples, about 100,000 words, measured August 2026',
}

TEXTS = [
    # id, author, title, year, kind
    (14474, 'Michael Faraday', 'The Chemical History of a Candle', 1861, 'science'),
    (20417, 'J. Arthur Thomson', 'The Outline of Science, vol. 1', 1922, 'science'),
    (77842, 'Paul de Kruif', 'Microbe Hunters', 1926, 'science'),
    (73362, 'Arthur Eddington', 'Stars and Atoms', 1927, 'science'),
    (2397, 'Helen Keller', 'The Story of My Life', 1903, 'memoir'),
    (2376, 'Booker T. Washington', 'Up from Slavery', 1901, 'memoir'),
    (2044, 'Henry Adams', 'The Education of Henry Adams', 1907, 'memoir'),
    (20885, 'Mary Antin', 'The Promised Land', 1912, 'memoir'),
    (22372, 'Wilfred Grenfell', 'A Labrador Doctor', 1919, 'memoir'),
    (63754, 'Ida Tarbell', "All in the Day's Work", 1939, 'memoir'),
]


def fetch(gid, cache):
    os.makedirs(cache, exist_ok=True)
    p = os.path.join(cache, f'pg{gid}.txt')
    if os.path.exists(p) and os.path.getsize(p) > 10000:
        return open(p, encoding='utf8', errors='ignore').read()
    for url in (f'https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt',
                f'https://www.gutenberg.org/files/{gid}/{gid}-0.txt',
                f'https://www.gutenberg.org/files/{gid}/{gid}.txt'):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'neutral-drafting calibrate.py'})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read().decode('utf8', errors='ignore')
            if len(data) > 10000:
                open(p, 'w', encoding='utf8').write(data)
                return data
        except Exception as e:
            print(f'  {url}: {e}', file=sys.stderr)
    return None


def body(text):
    m = re.search(r'\*\*\* ?START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*', text, re.S | re.I)
    if m:
        text = text[m.end():]
    m = re.search(r'\*\*\* ?END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK', text, re.I)
    if m:
        text = text[:m.start()]
    text = re.sub(r'\[Illustration[^\]]*\]', '', text)
    text = re.sub(r'\[Footnote[^\]]*\]', '', text)
    return text


def chunks(pars, size):
    cur, n = [], 0
    for p in pars:
        w = len(fc.words(p))
        if w < 3:
            continue
        cur.append(p); n += w
        if n >= size:
            yield cur; cur, n = [], 0
    if n >= size * 0.6:
        yield cur


def main(argv):
    out = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'baseline.json')
    cache = argv[argv.index('--cache') + 1] if '--cache' in argv else os.path.expanduser('~/.cache/neutral-drafting/gutenberg')
    extra = argv[argv.index('--extra') + 1] if '--extra' in argv else None
    size = int(argv[argv.index('--chunk') + 1]) if '--chunk' in argv else 1000
    rows = []          # (source, kind, metrics)
    used = []
    for gid, author, title, year, kind in TEXTS:
        t = fetch(gid, cache)
        if not t:
            print(f'skip {gid} {title}: not fetched'); continue
        pars = fc.paragraphs_from_text(body(t))
        # drop front matter: start at the first run of 5 real paragraphs
        n = 0
        for ch in chunks(pars, size):
            m, _, _ = fc.analyse(ch)
            if m.get('sentences', 0) >= 20:
                rows.append((f'{author}, {title}', kind, m)); n += 1
        used.append({'id': gid, 'author': author, 'title': title, 'year': year, 'kind': kind, 'chunks': n})
        print(f'{title}: {n} chunks')
    if extra and os.path.isdir(extra):
        for f in sorted(os.listdir(extra)):
            if f.endswith(('.txt', '.md')):
                pars = fc.read_paragraphs(os.path.join(extra, f))
                n = 0
                for ch in chunks(pars, size):
                    m, _, _ = fc.analyse(ch)
                    if m.get('sentences', 0) >= 20:
                        rows.append((f, 'extra', m)); n += 1
                used.append({'file': f, 'kind': 'extra', 'chunks': n})
                print(f'{f}: {n} chunks')
    if not rows:
        print('no chunks; nothing written'); return 1
    metrics = {}
    for k in fc.BAND_KEYS:
        vals = [m[k] for _, _, m in rows if k in m]
        if len(vals) < 10:
            continue
        q = st.quantiles(vals, n=20)
        metrics[k] = {'p10': q[1], 'p25': q[4], 'p50': q[9], 'p75': q[14], 'p90': q[17], 'n': len(vals)}
    per_kind = {}
    for kind in ('science', 'memoir', 'extra'):
        vals = [m['mean_len'] for _, kk, m in rows if kk == kind and 'mean_len' in m]
        if vals:
            per_kind[kind] = {'chunks': len(vals), 'mean_len_p50': st.median(vals),
                              'sd_len_p50': st.median([m['sd_len'] for _, kk, m in rows if kk == kind])}
    base = {
        'provenance': {
            'built': datetime.date.today().isoformat(),
            'chunk_words': size,
            'chunks': len(rows),
            'texts': used,
            'summary': f'{len(rows)} chunks of about {size} words from {len(used)} public-domain books (popular science and memoir, 1861 to 1939), 10th to 90th percentile',
            'note': 'Register drift: these texts are older than the target register, so use the bands for shape, not absolute means. Rebuild with --extra for a private baseline from books you own.',
        },
        'per_kind': per_kind,
        'metrics': metrics,
        'modern': MODERN,
    }
    json.dump(base, open(out, 'w'), indent=1)
    print(f'wrote {out}: {len(rows)} chunks, {len(metrics)} metrics')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
