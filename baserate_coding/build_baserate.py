"""Build the base-rate census coding set from the Wolf 1928 letters.

Reads only local files; writes to analysis/linecoding/baserate/ (or a dry-run dir).
"""
import csv, json, re, random, sys, os, collections, difflib

ROOT = '~/VPS-staging/projects/spinoza-profile'
LDIR = f'{ROOT}/sources/en/letters_wolf1928'
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/analysis/linecoding/baserate'
SEED = 20261122

# ---------------------------------------------------------------- inputs
index = list(csv.DictReader(open(f'{LDIR}/_index.csv')))
ledger = list(csv.DictReader(open(f'{ROOT}/analysis/ledger.csv')))
L = {r['id']: r for r in ledger}
orig_key = json.load(open(f'{ROOT}/analysis/linecoding/_key_DO_NOT_OPEN.json'))
orig362 = set(orig_key.values())
orig_code_of = {v: k for k, v in orig_key.items()}

def norm(s):
    return re.sub(r'\s+', ' ', s).strip()

TR = str.maketrans({'’': "'", '‘': "'", '“': '"', '”': '"'})
def mnorm(s):
    return s.translate(TR)

def nwords(s):
    return len(s.split())

# ---------------------------------------------------------------- cleaning
DROP_FOOTNOTE = re.compile(r"^\*\s*(See |So the Latin|From the Latin|The Dutch original|\[Psalm)")
LEAD_HDR = re.compile(r'^(LETTER\b|To |Reply\b|Keply\b|\\JSeply|\[Reply|\(On the|Offers |Sends |B\. d\. S|B\. n\. S)')

# Per-letter manual trims of trailing/leading matter that the generic rules miss
# (strings are paragraph prefixes to drop wherever they occur).
EXTRA_DROP = {
    'ep047.md': ['Professor in the University of Heidelberg, and Councillor'],
    'ep067A.md': ['A Letter of NICHOLAS'],
}

def is_junk(p):
    if not re.search(r'[a-z]{3,}', p):
        return True            # page numbers, running heads in caps, OCR debris
    if re.fullmatch(r'(TO |FROM )?[A-Z][A-Z .]+\d{4}', p):
        return True
    return False

def paragraphs(fname):
    t = open(f'{LDIR}/{fname}').read()
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    ps = [norm(p) for p in re.split(r'\n\s*\n', t)]
    return [p for p in ps if p]

def clean_letter(fname, author):
    """Return (body_text, footnotes[(text, author)], log)."""
    ps = paragraphs(fname)
    log = []
    if fname == 'ep048B.md':
        # (1) is Hallmann's third-person report, not letter text; keep only (2) Bayle's fragment
        i = next(i for i, p in enumerate(ps) if p.startswith('(2)'))
        log.append(f'dropped Hallmann report paragraphs 0..{i-1}')
        ps = ps[i + 1:]       # also drops the salutation "(2) Sir and most illustrious Friend,"
    body, notes = [], []
    for p in ps:
        if any(p.startswith(x) for x in EXTRA_DROP.get(fname, [])):
            log.append(f'manual drop: {p[:60]}'); continue
        if p.startswith('*'):
            if DROP_FOOTNOTE.match(p) or nwords(p.lstrip('* ')) < 4:
                log.append(f'drop editor/citation note: {p[:60]}'); continue
            txt = p.lstrip('* ').strip()
            a = author
            if txt.startswith('Note by B. d. S.'):
                a = 'Spinoza'
            notes.append((txt, a)); continue
        if re.fullmatch(r'\[.*\]\.?', p) or re.fullmatch(r'\[[^\]]*', p):
            log.append(f'drop bracket: {p[:60]}'); continue
        if is_junk(p):
            log.append(f'drop junk: {p[:40]}'); continue
        body.append(p)
    # leading header: address lines, "Reply to...", salutation
    while body and (LEAD_HDR.match(body[0]) or nwords(body[0]) < 12):
        log.append(f'drop head: {body[0][:60]}'); body.pop(0)
    # rejoin paragraphs that the OCR page/column breaks split mid-sentence
    joined = []
    for p in body:
        if joined and (not re.search(r'[.!?:;"”’)\]]$', joined[-1]) or re.match(r'[a-z]', p)):
            joined[-1] += ' ' + p
        else:
            joined.append(p)
    body = joined
    # trailing: signature, date, place, postal address
    while body and nwords(body[-1]) < 12:
        log.append(f'drop tail: {body[-1][:60]}'); body.pop()
    return ' '.join(body), notes, log

# ---------------------------------------------------------------- sentences & chunks
ABBR = re.compile(r'(\b(Mr|Mrs|Dr|Messrs|St|Sr|Prof|viz|cf|Prop|Ch|No|Vol|Lib|Cap|vs|etc|i\.e|e\.g|Med|Jan|Feb|Sept|Oct|Nov|Dec)\.|\b[A-Z]\.|\bd\.|\bv\.)$')

def sentences(text):
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z“"‘\'(\[])', text)
    out = []
    for p in parts:
        if out and ABBR.search(out[-1]):
            out[-1] += ' ' + p
        else:
            out.append(p)
    return out

def split_long(s, cap=80):
    """Split a sentence over `cap` words at ; : or , boundaries into pieces <= cap."""
    if nwords(s) <= cap:
        return [s]
    for pat in [r'(?<=[;:])\s+', r'(?<=,)\s+']:
        pieces = re.split(pat, s)
        if len(pieces) > 1:
            out, cur = [], ''
            for pc in pieces:
                if cur and nwords(cur) + nwords(pc) > cap and nwords(cur) >= 15:
                    out.append(cur); cur = pc
                else:
                    cur = (cur + ' ' + pc).strip()
            if cur:
                out.append(cur)
            if all(nwords(x) <= cap for x in out):
                return out
            res = []
            for x in out:
                res.extend(split_long(x, cap) if nwords(x) > cap and x != s else [x])
            if all(nwords(x) <= cap for x in res):
                return res
    w = s.split()                         # last resort: hard split by words
    n = -(-len(w) // cap)
    size = -(-len(w) // n)
    return [' '.join(w[i:i + size]) for i in range(0, len(w), size)]

def chunk(sents, lo=30, hi=80, minlen=15):
    units = []
    for s in sents:
        units.extend(split_long(s, hi))
    chunks, cur = [], []
    for u in units:
        cw = sum(nwords(x) for x in cur)
        if cur and (cw >= lo or cw + nwords(u) > hi):
            chunks.append(' '.join(cur)); cur = []
        cur.append(u)
    if cur:
        chunks.append(' '.join(cur))
    if len(chunks) > 1 and nwords(chunks[-1]) < minlen and nwords(chunks[-2]) + nwords(chunks[-1]) <= hi:
        last = chunks.pop(); chunks[-1] += ' ' + last
    return chunks

# ---------------------------------------------------------------- masking
PERSONS = r"""Benedictus|despinoza|Spinoza|Nicholas|Spinosa|Spinozas?|Descartes|Cartesius|Boyle|Huygens|Hugens|Oldenburg|Blyenbergh|Blijenbergh|Bleyenbergh|Willem|William|Bleyen|Bergh|Bacon|Verulam|Yerulam|Borellus|Casearius|Serrarius|Meyer|Vries|Simon|Jelles|Jarig|Balling|Bouwmeester|Hudde|Velthuysen|Ostens|Leibniz|Fabritius|Graevius|Boxel|Hugo|Tschirnhaus|Tschirnhausen|Schuller|Burgh|Albert|Steno|Stenonius|Hevelius|Auzout|Kircher|Kepler|Clavius|Linus|Tydeman|Brechtelt|Vossius|Voetius|Yoetius|Alpakhar|Maimonides|Chasdai|Hobbes|Wierus|Cardanus|Lavater|Helvetius|Diemerbroeck|Hek|Lana|Oltius|Bourgeois|Kerckring|Vallon|Bronckhorst|Hallmann|Bayle|Huet|Chastillon|Alva|Mahomet|Mansvelt|Colbert|Tacquet|Thyraeus|Mersenne|Dimerbruck|Melanthon|Gassendi|Craenen|Grotius|Francis|Johannes|Gilles|Ehrenfried|Walter|Van der Meer|van der Meer|(?<=Mr\. )John|(?<=Mr\. )de V\.|(?<=Mr\. )von|(?<=Mr\. )D\.|Christian Huygens|(?<=Mr\. )Ser\.|Daniel|Henry|Lodewijk|Ludovicus|Lambert|Jacob Ostens|Gottfried|Ehrenfried|Walther?|Hooke|Wren|Rhenus|Dirk|Kerkering|Glazemaker|Rieuwertsz|Rieuwerts|Bresser|Koerbagh|Vries’|Tschirnhaus’|Descartes’|Elector Palatine|Prince of Orange|Duke of Alva|Bishop of Munster"""
PLACES = r"""Rhynsburg|Rijnsburg|Voorburgh?|VooRBURG|Hague|Amsterdam|London|Leyden|Leiden|Utrecht|Dordrecht|Schiedam|Heidelberg|Paris|Florence|Oxford|Dantzig|Danzig|Mainz|Maintz|Frankfort|Frankfurt|Caen|Cleves|Constantinople|Munster|Frisia|Overijsel|Tienen|England|France|Holland|Netherlands|Germany|Italy|Pall Mall|Baggyne Street|Nieuwstad|Niewe Gragt|Kortsteegh|Rotterdam|Uytregt|Zealand|Brazil|Sweden|Denmark|Rome"""
NATIONS = r"""English|Dutch|French|Frenchman|Swedish|Swede|Swedes|Brandenburger|Italian|Swiss|Germans?|Hollanders?"""
INSTIT = r"""Royal Society|Society|Royal"""
MONTHS = r"January|February|March|April|June|July|August|September|October|November|December|Jan|Feb|Sept|Oct|Nov|Dec"

INITIALS = [r'B\. ?d\. ?S\.?', r'B\. ?de ?S\.?', r'L\. ?M\.', r'J\. ?R\.', r'N\. ?N\.', r'L\. ?v\. ?V\.', r'G\. ?H\.', r'J\. ?L\.', r'P\. ?B\.', r'Z\. ?D\.']

def mask(s):
    for pat in INITIALS:
        s = re.sub(r'(?<!\w)' + pat + r'(?!\w)', '[name]', s)
    s = re.sub(r'\b(?:' + PERSONS.replace('\n', '') + r")(?:[’']s?)?(?!\w)", '[name]', s, flags=re.I)
    s = re.sub(r'\b(?:' + PLACES.replace('\n', '') + r')\b', '[place]', s, flags=re.I)
    s = re.sub(r'\b(?:' + NATIONS.replace('\n', '') + r')\b', '[nation]', s)
    s = re.sub(r'\b(?:' + INSTIT + r')\b', '[institution]', s)
    # dates: day + month, month + day, month + year, ordinal-of-month, bare years, bare month names
    s = re.sub(r'\b(?:the )?\d{1,2}(?: ?th| ?st| ?nd| ?rd)?(?: of)? (?:' + MONTHS + r')\.?\b', '[date]', s)
    s = re.sub(r'\b(?:' + MONTHS + r')\.? \d{1,2}\b', '[date]', s)
    s = re.sub(r'\bMay(?= \d)|(?<=\d )May\b', '[date]', s)
    s = re.sub(r'\b1[5-7]\d\d\b', '[date]', s)
    s = re.sub(r'\b(?:' + MONTHS + r')\b', '[date]', s)
    s = re.sub(r'\[name\](?:\s*\[name\])+', '[name]', s)
    s = re.sub(r'\[date\](?:[ ,]*\[date\])+', '[date]', s)
    return s

# ---------------------------------------------------------------- main
def main():
    os.makedirs(OUT, exist_ok=True)
    rows_by_file = collections.defaultdict(list)
    for r in ledger:
        if r['class'] in ('own-letter', 'letter-by-other'):
            f = r['file'].split('/')[-1]
            rows_by_file[f].append(r)

    passages = []      # dicts
    problems = []
    cleanlog = {}
    placed = set()
    for ix in index:
        f = ix['file']
        author = ix['sender'].strip()
        recip = ix['recipient'].strip()
        by_sp = ix['by_spinoza'] == 'True'
        body, notes, log = clean_letter(f, author)
        cleanlog[f] = log
        segs = [(body, author, False)] + [(n, a, True) for n, a in notes]
        for seg_text, seg_author, is_note in segs:
            if not seg_text:
                continue
            S = seg_text
            # locate ledger anchors in this segment
            anchors = []
            for r in rows_by_file.get(f, []):
                q = mnorm(norm(r['quote'])).lstrip('* ').strip()
                pos = mnorm(S).find(q)
                if pos < 0:
                    continue
                anchors.append([pos, pos + len(q), r])
            anchors.sort(key=lambda a: (a[0], -a[1]))
            # overlapping ledger quotes are all kept as units (text then appears twice)
            kept = sorted(anchors, key=lambda a: (a[0], a[1]))
            for i, a in enumerate(kept):
                for b in kept[i + 1:]:
                    if b[0] < a[1]:
                        problems.append(f"{f}: ledger {a[2]['id']} and {b[2]['id']} overlap; both kept as units")
            for a in kept:
                placed.add(a[2]['id'])
            # gaps
            cursor = 0
            pieces = []
            for a in kept:
                if a[0] > cursor:
                    pieces.append(('gap', cursor, a[0]))
                pieces.append(('anchor', a[0], a[1], a[2]))
                cursor = max(cursor, a[1])
            pieces.append(('gap', cursor, len(S)))
            for pc in pieces:
                if pc[0] == 'anchor':
                    r = pc[3]
                    passages.append(dict(file=f, author=seg_author, recipient=recip, is_note=is_note,
                                         start=pc[1], text=S[pc[1]:pc[2]], ledger_ids=[r['id']],
                                         unit='ledger', ledger_class=r['class'], ledger_tier=r['tier']))
                    continue
                g0, g1 = pc[1], pc[2]
                gtxt = S[g0:g1].strip()
                if not gtxt:
                    continue
                sents = sentences(gtxt)
                keep_s = []
                off = g0
                for s in sents:
                    p = S.find(s, off)
                    if p < 0:
                        p = off
                    off = p + len(s)
                    if nwords(s) >= 6 and mnorm(S).find(mnorm(s)) < p:
                        problems.append(f'{f}: dropped OCR-duplicated sentence: {s[:70]}')
                        continue
                    if nwords(s) >= 6 and any(s in S[k[0]:k[1]] for k in kept):
                        problems.append(f'{f}: dropped sentence duplicating a ledger quote: {s[:70]}')
                        continue
                    # also drop sentences that are a duplicated copy containing an anchor's text
                    keep_s.append(s)
                if not keep_s:
                    continue
                for c in chunk(keep_s):
                    if nwords(c) < 5:
                        problems.append(f'{f}: dropped fragment <5 words: {c!r}')
                        continue
                    passages.append(dict(file=f, author=seg_author, recipient=recip, is_note=is_note,
                                         start=S.find(c[:40], g0), text=c, ledger_ids=[], unit='census',
                                         ledger_class='', ledger_tier=''))
    # overlap mapping: every passage gets the ledger rows whose quote overlaps it (any class)
    # (anchors already exact; for census chunks, find partial overlaps, e.g. overlapping ledger quotes)
    for p in passages:
        if p['ledger_ids']:
            continue
        for r in rows_by_file.get(p['file'], []):
            q = norm(r['quote'])
            # overlap if a 8-word window of q appears in passage
            w = q.split()
            hit = False
            for i in range(0, max(1, len(w) - 7), 4):
                if ' '.join(w[i:i + 8]) in p['text']:
                    hit = True; break
            if hit:
                p.setdefault('overlap_ids', []).append(r['id'])

    # ledger rows not placed
    unplaced = [r for r in ledger if r['class'] in ('own-letter', 'letter-by-other') and r['id'] not in placed]
    return passages, problems, cleanlog, unplaced

def wordset(s):
    return set(re.findall(r"[a-z]+", mnorm(s).lower()))

def finalize(passages, problems, cleanlog, unplaced):
    idx = {ix['file']: ix for ix in index}
    # equivalents for ledger rows quoted from another translation of the same letter
    EQUIV_FILE = {'L0724': 'ep053.md', 'L0725': 'ep053.md', 'L0726': 'ep053.md',
                  'L0897': 'ep084.md', 'L0898': 'ep084.md'}
    for r in unplaced:
        q = wordset(r['quote'])
        cand = [p for p in passages if p['file'] == EQUIV_FILE.get(r['id'])]
        best = sorted(cand, key=lambda p: -len(q & wordset(p['text'])) / max(1, len(q)))[:1]
        for p in best:
            ov = len(q & wordset(p['text'])) / max(1, len(q))
            if True:
                p.setdefault('equiv_ids', []).append(r['id'])
                problems.append(f"{r['id']} ({r['file'].split('/')[-1]}, other translation) mapped to {p['file']} passage (word overlap {ov:.2f})")
    random.Random(SEED).shuffle(passages)
    key, rows = {}, []
    for i, p in enumerate(passages, 1):
        code = f'B{i:04d}'
        ix = idx[p['file']]
        lid = p['ledger_ids'][0] if p['ledger_ids'] else None
        masked = mask(p['text'])
        rows.append((code, masked))
        key[code] = dict(
            file=p['file'], letter='Ep. ' + ix['ep'], date=ix['date'],
            author=p['author'], author_is_spinoza=(p['author'] == 'Spinoza'),
            recipient=p['recipient'], footnote=p['is_note'],
            unit=('ledger quote' if lid else 'census chunk'),
            in_existing_362=bool(lid and lid in orig362),
            original_code=orig_code_of.get(lid),
            ledger_id=lid, ledger_class=p['ledger_class'] or None, ledger_tier=p['ledger_tier'] or None,
            overlapping_ledger_ids=p.get('overlap_ids', []),
            same_content_other_translation_ledger_ids=p.get('equiv_ids', []),
            words=nwords(p['text']), masked=(masked != p['text']), text_unmasked=p['text'])
    return rows, key

if __name__ == '__main__' and os.environ.get('FINAL'):
    passages, problems, cleanlog, unplaced = main()
    rows, key = finalize(passages, problems, cleanlog, unplaced)
    with open(os.path.join(OUT, 'lines_masked_baserate.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['code', 'quote']); w.writerows(rows)
    json.dump(key, open(os.path.join(OUT, '_key_baserate_DO_NOT_OPEN.json'), 'w'), indent=1, ensure_ascii=False)
    json.dump(dict(problems=problems, cleanlog=cleanlog), open(os.path.join(OUT, '_build_log_DO_NOT_OPEN.json'), 'w'), indent=1, ensure_ascii=False)
    print(len(rows), 'rows written')
elif __name__ == '__main__':
    passages, problems, cleanlog, unplaced = main()
    json.dump(dict(passages=passages, problems=problems, cleanlog=cleanlog,
                   unplaced=[(r['id'], r['class'], r['tier'], r['file'], r['speaker'], r['quote'][:100]) for r in unplaced]),
              open(os.path.join(OUT, '_build_debug.json'), 'w'), indent=1, ensure_ascii=False)
    print(len(passages), 'passages')
