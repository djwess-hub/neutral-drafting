#!/usr/bin/env python3
"""Measure book prose against the book register. Reports; does not rewrite.

usage:  flow_check.py <file> [<file> ...] [--verbose] [--json] [--baseline PATH]
        flow_check.py --stdin                 read text from stdin
        flow_check.py --profile <files...>    rhythm fingerprint across files (for book-voice)
        flow_check.py --stamp YYYY-MM-DD <file>
        flow_check.py --read-stamp <file>
Reads .md, .txt, .docx. Standard library only.

Every number is shown beside the 10th to 90th percentile band of human book prose from
baseline.json (built by calibrate.py). Outside the band is a prompt to look, not a verdict.
"""
import os, re, sys, json, zipfile, statistics as st
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
STAMP_KEY = 'book_register'


def shared_dir():
    for c in (os.path.expanduser('~/.claude/neutral-drafting'),
              os.path.normpath(os.path.join(HERE, '..', '..', 'neutral-drafting'))):
        if os.path.isdir(os.path.join(c, 'lexicon')):
            return c
    return None


def load_list(name):
    d = shared_dir()
    if not d:
        return []
    p = os.path.join(d, 'lexicon', name)
    if not os.path.exists(p):
        return []
    return [l.strip().lower() for l in open(p, encoding='utf8')
            if l.strip() and not l.startswith('#')]


TIER1 = load_list('tier1_words.txt')
TIER2 = set(load_list('kobak_style_words.txt'))
PHRASES = load_list('tell_phrases.txt')
TRANSITIONS = sorted(load_list('transitions.txt'), key=len, reverse=True)

# ------------------------------------------------------------------ extraction
LABEL_MAX_WORDS = 8


def looks_like_label(s):
    s = s.strip()
    if not s:
        return True
    if len(s.split()) <= LABEL_MAX_WORDS and not re.search(r'[.!?]["\')\]]?\s*$', s):
        return True
    letters = re.sub(r'[^A-Za-z]', '', s)
    return bool(letters) and letters.isupper() and len(s.split()) <= 12


def paragraphs_from_text(text):
    """Blank-line separated blocks. Markdown structure is stripped; labels are dropped."""
    text = text.replace('\r\n', '\n')
    if text.startswith('---'):
        parts = text.split('---', 2)
        if len(parts) == 3:
            text = parts[2]
    text = re.sub(r'```.*?```', '', text, flags=re.S)
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    out = []
    for block in re.split(r'\n\s*\n', text):
        lines = [l.strip() for l in block.split('\n') if l.strip()]
        if not lines:
            continue
        if all(l.startswith('#') for l in lines):
            continue
        if all(l.startswith('|') for l in lines):
            continue
        # list items become their own paragraphs; blockquotes are prose
        items = []
        cur = []
        for l in lines:
            l = re.sub(r'^>\s?', '', l)
            m = re.match(r'^(\s*[-*+]|\s*\d+[.)])\s+(.*)', l)
            if m:
                if cur:
                    items.append(' '.join(cur)); cur = []
                items.append(m.group(2))
            else:
                cur.append(l)
        if cur:
            items.append(' '.join(cur))
        for it in items:
            it = re.sub(r'\*\*|__|(?<!\w)[*_](?!\s)|(?<!\s)[*_](?!\w)', '', it)  # bold/italic
            it = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', it)                      # links
            it = re.sub(r'`([^`]*)`', r'\1', it)
            it = re.sub(r'\[\[([^\]|]+)(\|[^\]]+)?\]\]', r'\1', it)
            if not looks_like_label(it):
                out.append(it.strip())
    return out


def paragraphs_from_docx(p):
    with zipfile.ZipFile(p) as z:
        xml = z.read('word/document.xml').decode('utf8', 'ignore')
    heading = re.compile(r'w:pStyle w:val="(Heading|Title|Subtitle)')
    out = []
    for para in re.split(r'</w:p>', xml):
        txt = re.sub(r'<[^>]+>', '', re.sub(r'<w:tab[^>]*/>', ' ', para)).strip()
        if txt and not heading.search(para) and not looks_like_label(txt):
            out.append(txt)
    return out


def read_paragraphs(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.docx':
        return paragraphs_from_docx(path)
    return paragraphs_from_text(open(path, encoding='utf8', errors='ignore').read())

# ---------------------------------------------------------------- tokenizing
ABBR = ['Dr', 'Mr', 'Mrs', 'Ms', 'St', 'Jr', 'Sr', 'Prof', 'Gen', 'Col', 'Capt', 'Lt', 'Sgt',
        'vs', 'etc', 'e.g', 'i.e', 'cf', 'No', 'Fig', 'Vol', 'Ch', 'pp', 'p', 'a.m', 'p.m',
        'Inc', 'Ltd', 'Co', 'Mt', 'Ave', 'Rd', 'U.S', 'U.K', 'Jan', 'Feb', 'Mar', 'Apr', 'Jun',
        'Jul', 'Aug', 'Sep', 'Sept', 'Oct', 'Nov', 'Dec']
_ABBR_RE = re.compile(r'\b(' + '|'.join(re.escape(a) for a in ABBR) + r')\.')
_INIT_RE = re.compile(r'\b([A-Z])\.(?=\s+[A-Z])')


def split_sentences(par):
    t = _ABBR_RE.sub(lambda m: m.group(1) + '․', par)
    t = _INIT_RE.sub(lambda m: m.group(1) + '․', t)
    t = re.sub(r'(\d)\.(\d)', r'\1․\2', t)
    t = re.sub(r'([.!?]["\'”’]?)\s+(?=["\'“‘(\[]?[A-Z0-9])', r'\1\n', t)
    return [s.replace('․', '.').strip() for s in t.split('\n') if s.strip()]


WORD_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’-]*")


def words(s):
    return WORD_RE.findall(s)


def syllables(w):
    w = w.lower()
    w = re.sub(r'[^a-z]', '', w)
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r'(?:[^laeiouy]es|ed|[^laeiouy]e)$', '', w)
    w = re.sub(r'^y', '', w)
    return max(1, len(re.findall(r'[aeiouy]{1,2}', w)))


STOP = set("""a an the and or but so yet nor for of to in on at by with from as into onto than then
that this these those it its i me my we us our you your he him his she her they them their is are was
were be been being am do does did done have has had having will would shall should can could may might
must not no nor if when while where which who whom whose what why how there here very just also too
only own same such more most some any all each both few many much other another over under again
further once about above below between through during before after up down out off because until
against among along across around behind beyond near since without within upon toward towards
one two three four five six seven eight nine ten first second last next new old""".split())

CONNECTIVE_OPENERS = set("""but so and yet then now however still instead because when after before
if although while once since as though whereas meanwhile later eventually next finally first second
third thus therefore hence nevertheless nonetheless besides moreover furthermore also otherwise""".split())
PRONOUNS = set("i we you he she they it me us him her them".split())
ARTICLES = set("a an the".split())
PREPS = set("in on at by during for from with over under after before behind beyond across through".split())

PARTICIPLE_STOP = set("""nothing something anything everything morning evening thing king ring sing
bring during string wing spring sibling ceiling building meaning feeling being according including
following regarding concerning notwithstanding willing cunning darling herring pudding wedding
clothing dwelling offspring earring lightning shilling stocking farthing swing sting fling cling
pending owing bearing bedding footing lodging heading landing painting drawing writing reading
opening evening morning warning""".split())

NOMINAL_RE = re.compile(r"\b\w{5,}(?:tion|sion|ment|ness|ance|ence|ity|ization|isation)s?\b", re.I)
NOMINAL_STOP = set("""nation station mansion cushion basement apartment department government
parliament instrument equipment document ambulance city university mention question fiction edition
portion passion mission vision fashion pension tension moment cement business witness darkness
illness wilderness happiness kindness sickness madness weakness sadness loneliness distance chance
dance romance entrance instance insurance silence science sentence audience evidence experience
difference conference presence absence patience community majority minority security authority
reality activity opportunity identity quality position condition section direction action motion
function attention information education relation relationship""".split())

SUMMARY_OPENERS = re.compile(r"^(in this way|this is why|in short|in sum|overall|ultimately|in the end|"
                             r"in other words|that is why|thus|taken together|all of this|the lesson|"
                             r"what this means|the point is|this shows|this means|in conclusion|to sum up|"
                             r"and that is|and so|so,? in)\b", re.I)

IRREGULAR_PAST = set("""said told went came saw took gave made got put ran sat stood knew thought felt
heard left kept held began found brought wrote met lost fell rose spoke drove ate drank slept woke
became bought caught taught sent spent built sold paid meant led read broke chose threw flew
grew drew wore tore swam rang sang sank shook shone shot shut sped stole struck swept swung
understood won withdrew forgot forgave hid hit hurt let lay lit rode rung sought sewn""".split())
DIALOGUE_VERBS = set("said asked told replied answered shouted whispered muttered called".split())


def not_x_but_y(s):
    l = s.lower()
    if re.search(r"\b(?:it's|it is|this is|that is|this isn't|that isn't|was|were|are|is)\s+not\b[^.;!?]{2,60}?\b(?:but|it's|it is|rather)\b", l):
        return True
    if re.search(r"\bnot (?:just|only|merely|simply|because)\b[^.;!?]{2,70}?\b(?:but|also)\b", l):
        return True
    return False


def tricolon(s):
    if re.search(r"\b\w+ly, \w+ly,? and \w+ly\b", s):
        return True
    if re.search(r"\b[a-z]+, [a-z]+,? and [a-z]+\b(?![,\w])", s) and len(words(s)) <= 14:
        return True
    return False

# ------------------------------------------------------------------- metrics


def analyse(paragraphs):
    sents = []            # (para_idx, text, nwords)
    for pi, p in enumerate(paragraphs):
        for s in split_sentences(p):
            n = len(words(s))
            if n:
                sents.append((pi, s, n))
    lens = [n for _, _, n in sents]
    nw = sum(lens)
    ns = len(sents)
    m = {'words': nw, 'sentences': ns, 'paragraphs': len(paragraphs)}
    cands = {}
    if ns < 2:
        return m, cands, sents
    # rhythm
    m['mean_len'] = st.mean(lens)
    m['median_len'] = st.median(lens)
    m['sd_len'] = st.pstdev(lens)
    m['cv_len'] = m['sd_len'] / m['mean_len'] if m['mean_len'] else 0
    q = st.quantiles(lens, n=4) if ns >= 4 else [lens[0], lens[0], lens[-1]]
    m['iqr_len'] = q[2] - q[0]
    m['share_lt8'] = sum(1 for n in lens if n < 8) / ns
    m['share_gt30'] = sum(1 for n in lens if n > 30) / ns
    run, best, best_end = 1, 1, 0
    for i in range(1, ns):
        if abs(lens[i] - lens[i - 1]) <= 3:
            run += 1
            if run > best:
                best, best_end = run, i
        else:
            run = 1
    m['longest_band_run'] = best
    if best >= 5:
        cands['band_run'] = [' | '.join(f'{s[:50]}...' if len(s) > 50 else s for _, s, _ in sents[best_end - best + 1:best_end + 1])]
    if ns >= 10:
        m['flattest_window_range'] = min(max(lens[i:i + 10]) - min(lens[i:i + 10]) for i in range(ns - 9))
    alt = 1
    for i in range(2, ns):
        d1, d2 = lens[i - 1] - lens[i - 2], lens[i] - lens[i - 1]
        if abs(d1) >= 5 and abs(d2) >= 5 and (d1 > 0) != (d2 > 0):
            alt += 1
            if alt >= 6:
                cands.setdefault('alternation', []).append(f'sentences {i - alt + 1} to {i + 1}')
                alt = 1
        else:
            alt = 1
    # paragraphs
    pw = [sum(n for pi2, _, n in sents if pi2 == pi) for pi in range(len(paragraphs))]
    ps = [sum(1 for pi2, _, _ in sents if pi2 == pi) for pi in range(len(paragraphs))]
    pw = [x for x in pw if x]
    ps = [x for x in ps if x]
    if pw:
        m['para_words_mean'] = st.mean(pw)
        m['para_words_sd'] = st.pstdev(pw) if len(pw) > 1 else 0
        m['para_sents_mean'] = st.mean(ps)
        m['one_sentence_share'] = sum(1 for x in ps if x == 1) / len(ps)
        m['consecutive_one_sentence'] = sum(1 for i in range(1, len(ps)) if ps[i] == 1 and ps[i - 1] == 1)
        multi = 0; last_short = 0
        for pi in range(len(paragraphs)):
            ls = [(s, n) for pi2, s, n in sents if pi2 == pi]
            if len(ls) >= 3:
                multi += 1
                if ls[-1][1] <= min(n for _, n in ls):
                    last_short += 1
            if ls and SUMMARY_OPENERS.search(ls[-1][0]) and len(ls) > 1:
                cands.setdefault('summary_closer', []).append(ls[-1][0])
        m['last_shortest_share'] = last_short / multi if multi else 0
    # openers
    op = Counter(); firsts = []
    capmid = Counter()
    for _, s, _ in sents:
        for w in words(s)[1:]:
            if w[0].isupper():
                capmid[w] += 1
    for _, s, _ in sents:
        ws = words(s)
        f = ws[0]; fl = f.lower(); firsts.append(fl)
        s0 = s.lstrip()[0]
        if s0 in '"“‘\'':
            op['quotation'] += 1
        elif fl in PRONOUNS:
            op['pronoun'] += 1
        elif fl in ARTICLES:
            op['article'] += 1
        elif fl in CONNECTIVE_OPENERS:
            op['connective'] += 1
        elif fl in PREPS or re.match(r'^(one|two|three|four|five|six|ten|twenty|years?|weeks?|months?|days?|that|later|early|late)$', fl):
            op['time or place'] += 1
        elif fl in ('there', 'here') or (fl == 'it' and len(ws) > 1 and ws[1].lower() in ('is', 'was')):
            op['expletive'] += 1
        elif fl.endswith('ly'):
            op['adverb'] += 1
        elif fl.endswith('ing') and fl not in PARTICIPLE_STOP:
            op['participle'] += 1
        elif capmid[f] >= 1:
            op['name'] += 1
        else:
            op['other'] += 1
    m['openers'] = {k: round(v / ns, 3) for k, v in op.most_common()}
    for i in range(2, ns):
        if firsts[i] == firsts[i - 1] == firsts[i - 2] and firsts[i] not in ('i',):
            cands.setdefault('same_opener_run', []).append(f'"{firsts[i]}" x3 at sentence {i - 1}')
        w2 = [' '.join(w.lower() for w in words(sents[j][1])[:2]) for j in (i - 2, i - 1, i)]
        if w2[0] == w2[1] == w2[2] and len(words(sents[i][1])) > 2:
            cands.setdefault('anaphora', []).append(f'"{w2[0]}..." x3 at sentence {i - 1}')
    # grammar
    part = []
    for _, s, _ in sents:
        for mm in re.finditer(r",\s+([a-z]+ing)\b(?=\s+[a-z])", s):
            w = mm.group(1)
            if w not in PARTICIPLE_STOP and len(w) > 5:
                part.append((w, s))
    m['participial_per100s'] = 100 * len(part) / ns
    cands['participial_tail'] = [f'", {w}": {s}' for w, s in part]
    noms = [w for _, s, _ in sents for w in NOMINAL_RE.findall(s) if w.lower() not in NOMINAL_STOP]
    m['nominal_per100w'] = 100 * len(noms) / nw
    m['nominal_top'] = [w for w, _ in Counter(x.lower() for x in noms).most_common(8)]
    cop = [s for _, s, _ in sents if re.search(r"\b(serves|serve|served|stands|stand|stood|acts|act|acted) as\b|\bboasts?\b|\brepresents? a\b", s, re.I)]
    cands['copula_avoidance'] = cop
    pas = sum(1 for _, s, _ in sents if re.search(r"\b(is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?\w+(?:ed|en)\b", s))
    m['passive_per100s'] = 100 * pas / ns
    # tells
    t1 = []
    for _, s, _ in sents:
        l = s.lower()
        for stem in TIER1:
            if re.search(r'\b' + re.escape(stem), l):
                t1.append((stem, s))
    m['tier1_per1000'] = 1000 * len(t1) / nw
    cands['tier1'] = [f'{stem}: {s}' for stem, s in t1]
    ph = []
    for _, s, _ in sents:
        l = s.lower()
        for p in PHRASES:
            if p in l:
                ph.append((p, s))
    m['phrase_per1000'] = 1000 * len(ph) / nw
    cands['phrase'] = [f'"{p}": {s}' for p, s in ph]
    allw = [w.lower() for _, s, _ in sents for w in words(s)]
    m['tier2_per1000'] = 1000 * sum(1 for w in allw if w in TIER2) / nw
    cands['not_x_but_y'] = [s for _, s, _ in sents if not_x_but_y(s)]
    for i in range(1, ns):
        a, b = sents[i - 1][1], sents[i][1]
        if re.match(r"^(It's not|It is not|This isn't|This is not|That's not|That is not)\b", a) and re.match(r"^(It's|It is|This is|That's|That is)\b", b):
            cands['not_x_but_y'].append(a + ' || ' + b)
        if a.endswith('?') and sents[i][2] <= 6:
            cands.setdefault('self_posed_question', []).append(a + ' || ' + b)
    cands['tricolon'] = [s for _, s, _ in sents if tricolon(s)]
    for i in range(2, ns):
        if lens[i] <= 4 and lens[i - 1] <= 4 and lens[i - 2] <= 4:
            cands.setdefault('fragment_run', []).append(' | '.join(sents[j][1] for j in (i - 2, i - 1, i)))
    text_all = ' '.join(s for _, s, _ in sents)
    m['emdash_per1000'] = 1000 * (text_all.count('—') + len(re.findall(r'\s[–-]\s', text_all))) / nw
    m['semicolon_per1000'] = 1000 * text_all.count(';') / nw
    m['question_per1000'] = 1000 * text_all.count('?') / nw
    m['exclaim_per1000'] = 1000 * text_all.count('!') / nw
    m['paren_per1000'] = 1000 * text_all.count('(') / nw
    m['first_person_per1000'] = 1000 * sum(1 for w in allw if w in ('i', 'me', 'my', 'mine', 'myself')) / nw
    m['dialogue_share'] = sum(1 for _, s, _ in sents if re.search(r'["“]', s)) / ns
    # cohesion
    def content(s):
        return {re.sub(r"(ies|es|s|ed|ing)$", '', w.lower()) for w in words(s) if w.lower() not in STOP and len(w) > 3}
    zero = high = pairs = 0
    for i in range(1, ns):
        if sents[i][0] != sents[i - 1][0]:
            continue
        a, b = content(sents[i - 1][1]), content(sents[i][1])
        if not a or not b:
            continue
        pairs += 1
        ov = len(a & b) / min(len(a), len(b))
        if ov == 0:
            zero += 1
        elif ov > 0.5:
            high += 1
    if pairs:
        m['zero_overlap_share'] = zero / pairs
        m['high_overlap_share'] = high / pairs
    tr = 0
    for _, s, _ in sents:
        head = ' '.join(w.lower() for w in words(s)[:3])
        if any(head == t or head.startswith(t + ' ') for t in TRANSITIONS):
            tr += 1
    m['transition_share'] = tr / ns
    # rotation (rough)
    kinds = []
    for pi in range(len(paragraphs)):
        ls = [s for pi2, s, _ in sents if pi2 == pi]
        if not ls:
            continue
        ws = [w.lower() for s in ls for w in words(s)]
        if not ws:
            continue
        past = sum(1 for w in ws if (w.endswith('ed') and len(w) > 4 and not NOMINAL_RE.match(w)) or w in IRREGULAR_PAST)
        pron = sum(1 for w in ws if w in ('i', 'he', 'she', 'we', 'they', 'me', 'him', 'her', 'us', 'them'))
        dia = sum(s.count('"') + s.count('“') for s in ls) + sum(1 for w in ws if w in DIALOGUE_VERBS)
        abstract = sum(1 for w in ws if NOMINAL_RE.match(w) and w not in NOMINAL_STOP) + sum(1 for w in ws if w in TIER2)
        present = sum(1 for w in ws if w in ('is', 'are', 'means', 'percent', 'because', 'therefore', 'tends', 'often', 'usually'))
        scene = (past + pron + 2 * dia) / len(ws)
        expo = (abstract + present) / len(ws)
        kinds.append('scene' if scene > expo else 'exposition')
    if kinds:
        m['scene_share'] = kinds.count('scene') / len(kinds)
        run = best = 0
        for k in kinds:
            run = run + 1 if k == 'exposition' else 0
            best = max(best, run)
        m['longest_exposition_run'] = best
        m['rotation'] = ''.join('S' if k == 'scene' else 'e' for k in kinds)
    # readability
    syl = sum(syllables(w) for w in allw)
    m['fk_grade'] = 0.39 * (nw / ns) + 11.8 * (syl / nw) - 15.59
    m['reading_ease'] = 206.835 - 1.015 * (nw / ns) - 84.6 * (syl / nw)
    return m, cands, sents


# -------------------------------------------------------------------- report
BAND_KEYS = ['mean_len', 'median_len', 'sd_len', 'cv_len', 'iqr_len', 'share_lt8', 'share_gt30',
             'longest_band_run', 'flattest_window_range', 'para_words_mean', 'para_words_sd',
             'para_sents_mean', 'one_sentence_share', 'last_shortest_share', 'participial_per100s',
             'nominal_per100w', 'passive_per100s', 'tier1_per1000', 'phrase_per1000', 'tier2_per1000',
             'emdash_per1000', 'semicolon_per1000', 'question_per1000', 'exclaim_per1000',
             'paren_per1000', 'first_person_per1000', 'dialogue_share', 'zero_overlap_share',
             'high_overlap_share', 'transition_share', 'scene_share', 'longest_exposition_run',
             'fk_grade', 'reading_ease']


def load_baseline(path=None):
    for c in ([path] if path else []) + [os.path.join(shared_dir() or '', 'baseline.json'), os.path.join(HERE, 'baseline.json')]:
        if c and os.path.exists(c):
            return json.load(open(c))
    return None


def fmt(v):
    if isinstance(v, float):
        return f'{v:.2f}' if abs(v) < 10 else f'{v:.1f}'
    return str(v)


def band(base, key, v):
    if not base:
        return ''
    modern = base.get('modern', {})
    if key in modern:
        lo, hi = modern[key]['p10'], modern[key]['p90']
        pos = 'below' if v < lo else 'above' if v > hi else 'within'
        return f'   modern band {fmt(lo)} to {fmt(hi)}  ({pos})'
    if key not in base.get('metrics', {}):
        return ''
    b = base['metrics'][key]
    lo, hi = b['p10'], b['p90']
    pos = 'below' if v < lo else 'above' if v > hi else 'within'
    return f'   band {fmt(lo)} to {fmt(hi)}  ({pos})'


def section(title, hint, items, verbose, tag=None):
    n = len(items)
    print(f'\n  -- {title} ({n}) --  {hint}')
    if not items:
        print('     none')
        return
    for it in (items if verbose else items[:30]):
        print(f'     {it[:220]}')
    if not verbose and n > 30:
        print(f'     ... {n - 30} more (use --verbose)')


def report(name, m, cands, base, verbose):
    print(f'== {name} ==')
    if m.get('sentences', 0) < 2:
        print('  too little prose to measure'); return
    print(f"  {m['words']} words, {m['sentences']} sentences, {m['paragraphs']} paragraphs")
    print(f"  FLOOR ONLY  FK grade {m['fk_grade']:.1f} | reading ease {m['reading_ease']:.1f}. A good score proves nothing.")

    def row(label, key):
        if key in m:
            print(f'     {label:<34}{fmt(m[key]):>7}{band(base, key, m[key])}')
    print('\n  -- rhythm --  the tell is low spread, not any particular mean')
    for lab, k in [('mean sentence length', 'mean_len'), ('median', 'median_len'), ('spread (sd)', 'sd_len'),
                   ('spread / mean (cv)', 'cv_len'), ('share under 8 words', 'share_lt8'),
                   ('share over 30 words', 'share_gt30'), ('longest same-weight run', 'longest_band_run'),
                   ('flattest 10-sentence range', 'flattest_window_range')]:
        row(lab, k)
    section('same-weight runs of 5+', 'break the run: one fragment, one earned long sentence', cands.get('band_run', []), verbose)
    section('mechanical alternation', 'short-long-short-long for 6+; vary naturally', cands.get('alternation', []), verbose)
    print('\n  -- paragraphs --  one idea each; land on the shortest sentence')
    for lab, k in [('mean words', 'para_words_mean'), ('spread (sd)', 'para_words_sd'), ('mean sentences', 'para_sents_mean'),
                   ('one-sentence share', 'one_sentence_share'), ('last sentence is shortest', 'last_shortest_share')]:
        row(lab, k)
    if m.get('consecutive_one_sentence'):
        print(f"     consecutive one-sentence paragraphs: {m['consecutive_one_sentence']}  (two in a row is a tell)")
    section('summary-closer candidates', 'end on a fact, image, person or spoken line instead', cands.get('summary_closer', []), verbose)
    print('\n  -- openers --  share of sentences by first word')
    print('     ' + ', '.join(f'{k} {v:.0%}' for k, v in m.get('openers', {}).items()))
    section('same first word x3', 'vary the opener', cands.get('same_opener_run', []), verbose)
    section('anaphora (same first two words x3)', 'a tell unless it is the point', cands.get('anaphora', []), verbose)
    print('\n  -- grammar --  Reinhart tells; read each candidate')
    for lab, k in [('participial tails per 100 sentences', 'participial_per100s'), ('nominalisations per 100 words', 'nominal_per100w'),
                   ('passives per 100 sentences', 'passive_per100s')]:
        row(lab, k)
    if m.get('nominal_top'):
        print('     most frequent nominalisations: ' + ', '.join(m['nominal_top']))
    section('participial tails', 'give the -ing clause its own subject and sentence', cands.get('participial_tail', []), verbose)
    section('copula avoidance', '"serves as" / "stands as" / "boasts" for "is" or "has"', cands.get('copula_avoidance', []), verbose)
    print('\n  -- tells --  each candidate: is it doing work a plain statement could not?')
    for lab, k in [('tier-1 words per 1,000', 'tier1_per1000'), ('phrase tells per 1,000', 'phrase_per1000'),
                   ('tier-2 density per 1,000', 'tier2_per1000'), ('em-dashes per 1,000', 'emdash_per1000')]:
        row(lab, k)
    section('tier-1 words', 'replace with the plain word', cands.get('tier1', []), verbose)
    section('phrase tells', 'cut the phrase; keep the point', cands.get('phrase', []), verbose)
    section('not X but Y', 'say what it is', cands.get('not_x_but_y', []), verbose)
    section('self-posed question', 'do not ask what you answer in the next clause', cands.get('self_posed_question', []), verbose)
    section('tricolon candidates', 'use the real count', cands.get('tricolon', []), verbose)
    section('fragment runs', 'three fragments in a row', cands.get('fragment_run', []), verbose)
    print('\n  -- cohesion --  given-new chain; transitions')
    for lab, k in [('adjacent pairs sharing nothing', 'zero_overlap_share'), ('adjacent pairs restating', 'high_overlap_share'),
                   ('sentences opening on a connective', 'transition_share')]:
        row(lab, k)
    print('\n  -- rotation --  rough sort: S scene, e exposition')
    for lab, k in [('scene share', 'scene_share'), ('longest exposition run', 'longest_exposition_run')]:
        row(lab, k)
    if m.get('rotation'):
        print(f"     {m['rotation'][:120]}")
        if m.get('longest_exposition_run', 0) >= 3:
            print('     three or more exposition paragraphs in a row: bring in a person, a scene or a piece of evidence')
    print('\n  -- writer on the page --')
    for lab, k in [('first person per 1,000 words', 'first_person_per1000'), ('sentences with dialogue', 'dialogue_share'),
                   ('semicolons per 1,000', 'semicolon_per1000'), ('questions per 1,000', 'question_per1000'),
                   ('exclamations per 1,000', 'exclaim_per1000'), ('parentheses per 1,000', 'paren_per1000')]:
        row(lab, k)
    if base:
        print(f"\n  baseline: {base.get('provenance', {}).get('summary', 'baseline.json')}")
        if base.get('modern'):
            print(f"  modern band: {base['modern'].get('_source', '')}")


def profile(paths):
    allp = []
    per = []
    for p in paths:
        pars = read_paragraphs(p)
        allp += pars
        m, _, _ = analyse(pars)
        per.append((os.path.basename(p), m))
    m, cands, _ = analyse(allp)
    print(f'# Rhythm fingerprint from {len(paths)} samples, {m["words"]} words, {m["sentences"]} sentences')
    for lab, k in [('mean sentence length', 'mean_len'), ('median', 'median_len'), ('spread (sd)', 'sd_len'),
                   ('share under 8 words', 'share_lt8'), ('share over 30 words', 'share_gt30'),
                   ('paragraph mean words', 'para_words_mean'), ('paragraph mean sentences', 'para_sents_mean'),
                   ('one-sentence paragraph share', 'one_sentence_share'), ('last sentence is shortest', 'last_shortest_share'),
                   ('sentences opening on a connective', 'transition_share'), ('first person per 1,000', 'first_person_per1000'),
                   ('sentences with dialogue', 'dialogue_share'), ('semicolons per 1,000', 'semicolon_per1000'),
                   ('parentheses per 1,000', 'paren_per1000'), ('em-dashes per 1,000', 'emdash_per1000'),
                   ('questions per 1,000', 'question_per1000'), ('exclamations per 1,000', 'exclaim_per1000'),
                   ('participial tails per 100 sentences', 'participial_per100s'), ('nominalisations per 100 words', 'nominal_per100w'),
                   ('tier-1 words per 1,000', 'tier1_per1000'), ('scene share (rough)', 'scene_share'), ('FK grade', 'fk_grade')]:
        if k in m:
            print(f'  {lab:<38}{fmt(m[k]):>7}')
    print('  openers: ' + ', '.join(f'{k} {v:.0%}' for k, v in m.get('openers', {}).items()))
    print('\n  per sample (mean len / sd / short share):')
    for name, mm in per:
        if 'mean_len' in mm:
            print(f'    {name:<40} {mm["mean_len"]:5.1f} / {mm["sd_len"]:4.1f} / {mm["share_lt8"]:.0%}')
    if cands.get('tier1') or cands.get('phrase'):
        print('\n  habits that are also tells (the register overrides these):')
        for it in (cands.get('tier1', []) + cands.get('phrase', []))[:15]:
            print('    ' + it[:160])


def stamp(path, date, read=False):
    ext = os.path.splitext(path)[1].lower()
    if ext not in ('.md', '.markdown', '.txt'):
        print(f'{path}: stamping supports markdown and text only'); return
    t = open(path, encoding='utf8').read()
    if read:
        mm = re.search(rf'^{STAMP_KEY}:\s*(\S+)', t, re.M)
        print(f'{path}: {mm.group(1) if mm else "NO STAMP"}'); return
    line = f'{STAMP_KEY}: {date}'
    if t.startswith('---'):
        a, fm, body = t.split('---', 2)
        fm = re.sub(rf'^{STAMP_KEY}:.*$', line, fm, flags=re.M) if re.search(rf'^{STAMP_KEY}:', fm, re.M) \
            else fm.rstrip() + '\n' + line + '\n'
        t = '---' + fm + '---' + body
    else:
        t = f'---\n{line}\n---\n\n' + t
    open(path, 'w', encoding='utf8').write(t)
    print(f'{path}: stamped {date}')


def main(argv):
    if not argv or '-h' in argv or '--help' in argv:
        print(__doc__); return 0
    verbose = '--verbose' in argv
    as_json = '--json' in argv
    base_path = argv[argv.index('--baseline') + 1] if '--baseline' in argv else None
    if '--stamp' in argv:
        date = argv[argv.index('--stamp') + 1]
        for p in argv:
            if os.path.exists(p) and p != date:
                stamp(p, date)
        return 0
    if '--read-stamp' in argv:
        for p in argv:
            if os.path.exists(p):
                stamp(p, None, read=True)
        return 0
    if '--profile' in argv:
        profile([a for a in argv if os.path.exists(a)]); return 0
    base = load_baseline(base_path)
    if '--stdin' in argv:
        pars = paragraphs_from_text(sys.stdin.read())
        m, cands, _ = analyse(pars)
        if as_json:
            print(json.dumps({'metrics': m, 'candidates': cands}, indent=1))
        else:
            report('(stdin)', m, cands, base, verbose)
        return 0
    paths = [a for a in argv if not a.startswith('--') and a != base_path]
    out = {}
    for p in paths:
        if not os.path.exists(p):
            print(f'{p}: not found'); continue
        m, cands, _ = analyse(read_paragraphs(p))
        out[p] = {'metrics': m, 'candidates': cands}
        if not as_json:
            report(p, m, cands, base, verbose)
            print()
    if as_json:
        print(json.dumps(out, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
