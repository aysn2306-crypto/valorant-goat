#!/usr/bin/env python3
"""Re-record intake: the new take of a few lines -> finished voice lines that drop into the old lines' slots, cut,
levelled and chained like the first take.

  python3 rerecord_intake.py --take NEW.mkv --words NEW_words.json --units units.json --names names.json \
      --lines DIR --line-words line_words.json --old-take take.wav --gain-db 6.2 --out OUTDIR [--apply] [--only 4,7b]

  --take        the re-record recording (mkv/wav/flac, any rate); the LEFT channel is used
  --words       its word times, ElevenLabs Scribe format: a list, or {"words": [...]}, of {text, start, end, type}
  --units       the recording sheet as JSON: [{"id": "7b", "sheet": 3, "phrases": ["First sentence.", "Second one."],
                "new_only": [1]}]. id = the voice line it replaces (or a new id); phrases = the words as they were SAID
                (paste them from the transcript); new_only = phrase numbers (from 0) that are not in the old line, so a
                missing read blocks the unit instead of falling back. Optional: "optional_unit": true, and
                "variant": {"id": "7b_long", "extra": ["A sentence that also makes a longer version."]}
  --names       optional spelling helpers: {"join": [["team", "fight", "teamfight"]], "alias": {"baker": "faker"},
                "digits": ["369"]} (words the transcriber splits, misspells, or numbers said digit by digit)
  --lines       folder of the current finished (chained) lines, <id>.wav, 48 kHz mono
  --line-words  {"<id>": {"dur": s, "words": [{"w", "type": "word", "t0", "t1", "take_t0"}]}}: word times inside each
                line, take_t0 = the word's time in --old-take
  --old-take    the first take as WAV, 48 kHz, for matching the level (leave out: --pregain is then needed)
  --gain-db     the gain chain_lines.py printed for the first take (its out_dir/chain.json "gain_db")
  --apply       copy the results into --lines and --line-words (old files kept as <lines>_pre_rr/ and *_pre_rr.json)

What it does, per unit:
 1. Every phrase is found at the LAST clean read in the new take (fuzzy match on spoken words; a read with a repeated
    word or a restart inside it is skipped for an earlier clean one and flagged). A phrase not re-read is taken from
    the old line, so the line stays whole; a new-only phrase that is missing blocks the unit.
 2. New pieces are cut by exact samples: start = first word - 60 ms, end = first quiet 20 ms after the last word
    (+20 ms), 8 ms / 15 ms fades. Phrases read in one go play as recorded (dead pauses trimmed); other joins get the
    normal pauses ('.' 0.62 s, ',' 0.22 s).
 3. Level: ONE pre-gain for the whole new take, so speech on the phrases read in both takes is as loud as in the first
    take. Then a gate on room tone between words (--no-gate to skip), then the chain and gain of chain_lines.py.
 4. Pauses inside new pieces get breath_pass.py (-10 dB, click peaks -8 dB more).
 5. REPORT.md: for every unit the read used (take times), what was said vs the sheet, flags, level old vs new.
Read REPORT.md before --apply. Words that differ from the sheet: the recording wins, then check facts and graphics.
Needs: ffmpeg, numpy, soundfile, pyloudnorm, and chain_lines.py + breath_pass.py beside this file."""
import argparse, difflib, json, os, re, shutil, subprocess, sys, time
import numpy as np, soundfile as sf, pyloudnorm as pyln

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                                     # also under python3 -I
from chain_lines import af
from breath_pass import breath_pass

SR = 48000; G = 1.0                                          # G: the chain gain, set from --gain-db
SPL = {'.': 0.62, ',': 0.22, '': 0.18}                       # pause at a splice between two reads
CAP = {'.': 0.90, ',': 0.55, '': 0.35}                       # longer than this inside one read = dead air
TGT = {'.': 0.62, ',': 0.32, '': 0.22}                       # what a dead pause becomes
LEAD, MIN_LEAD = 0.060, 0.015

# ---------------------------------------------------------------- words -> spoken tokens
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def n2w(n):
    if n < 20: return ONES[n].split()
    if n < 100: return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000: return [ONES[n // 100], 'hundred'] + (['and'] + n2w(n % 100) if n % 100 else [])
    return [str(n)]
def num_tokens(s):
    """'46%' -> forty six percent, '8.7' -> eight point seven, '2021' -> twenty twenty one; --names digits -> digit by digit"""
    pct = s.endswith('%'); s = s.rstrip('%')
    if s in DIGITS: out = [ONES[int(c)] for c in s]
    elif re.fullmatch(r'\d+\.\d+', s):
        a, b = s.split('.'); out = n2w(int(a)) + ['point'] + [ONES[int(c)] for c in b]
    elif re.fullmatch(r'(19|20)\d\d', s):
        out = n2w(int(s[:2])) + (n2w(int(s[2:])) if s[2:] != '00' else ['hundred'])
    elif s.isdigit(): out = n2w(int(s))
    else: out = [s]
    return out + (['percent'] if pct else [])
JOIN, ALIAS, DIGITS = {}, {}, set()                          # filled from --names
def raw_tokens(text):
    out = []
    for w in text.lower().replace('\u2019', "'").replace('-', ' ').split():
        w = w.strip('.,?!;:"()')
        if re.fullmatch(r'\d+(\.\d+)?%?', w): out += num_tokens(w); continue
        w = re.sub(r"[^a-z0-9']", '', w).replace("'", '')
        if w: out.append(ALIAS.get(w, w))
    return out
MERGE_END = {}   # take word index of a joined token's FIRST word -> index of its LAST word (without it a read
                 # ending on a joined word is cut after the first half)
def merge(tk, idx):
    """join two-word names into one token (Scribe and the sheet split them differently)"""
    o, oi, k = [], [], 0
    while k < len(tk):
        if k + 1 < len(tk) and (tk[k], tk[k + 1]) in JOIN:
            o.append(JOIN[(tk[k], tk[k + 1])]); oi.append(idx[k])
            if idx[k + 1] != idx[k]: MERGE_END[idx[k]] = idx[k + 1]
            k += 2
        else: o.append(tk[k]); oi.append(idx[k]); k += 1
    return o, oi
def toks(text):
    t = raw_tokens(text); return merge(t, list(range(len(t))))[0]
def punct(text):
    t = text.rstrip()
    return '.' if t and t[-1] in '.?!' else (',' if t.endswith(',') else '')

# ---------------------------------------------------------------- audio helpers
def load_mono(path):
    y = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-af', 'pan=mono|c0=c0', '-ar', str(SR), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(y, np.float32).copy()
def T(t): return int(round(t * SR))
def db_frames(x, hop=0.005):
    H = int(SR * hop); n = len(x) // H
    return 10 * np.log10(np.mean(x[:n * H].reshape(n, H) ** 2, axis=1) + 1e-12)
def ramp(n, up=True):
    r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, max(n, 1)))
    return (r if up else r[::-1]).astype(np.float32)
METER = pyln.Meter(SR)
def lufs(x):
    if len(x) < SR // 2: return float('nan')
    return float(METER.integrated_loudness(x.astype(np.float64)))

# ---------------------------------------------------------------- finding a phrase in a take
def tokenize_take(W):
    """spoken tokens of every Scribe word, with the word index of each token"""
    tk, wi = [], []
    for i, w in enumerate(W):
        if w['type'] != 'word': continue
        for t in raw_tokens(w['text']): tk.append(t); wi.append(i)
    return merge(tk, wi)
def align(P, tk, a, b):
    sm = difflib.SequenceMatcher(None, P, tk[a:b], autojunk=False)
    blocks = [m for m in sm.get_matching_blocks() if m.size]
    if not blocks: return None
    m = sum(x.size for x in blocks)
    j0 = blocks[0].b + a; j1 = blocks[-1].b + blocks[-1].size - 1 + a
    said = tk[j0:j1 + 1]
    if len(said) > len(P) * 1.25 + 2: return None                # skipped over a chunk: not one read
    ops = difflib.SequenceMatcher(None, P, said, autojunk=False).get_opcodes()
    return dict(score=m / len(P), j0=j0, j1=j1, first_ok=blocks[0].a <= 1, last_ok=blocks[-1].a + blocks[-1].size >= len(P) - 1, ops=ops, said=said)
def stumbles(said):
    """repeated words or restarts inside one read ('the the', 'make these make these')"""
    out = []
    for n in (1, 2, 3):
        for k in range(len(said) - 2 * n + 1):
            if said[k:k + n] == said[k + n:k + 2 * n] and said[k] not in ('very', 'really', 'no', 'twenty'):   # twenty: "2022" is said twenty twenty two
                out.append(' '.join(said[k:k + 2 * n]))
    return out
def find_reads(phrase, tk, wi, W):
    """every complete read of the phrase in the take, best first per overlapping group, in time order"""
    P = toks(phrase); L = len(P); cands = []
    starts = [j for j in range(len(tk)) if tk[j] in P[:2]]
    for j in starts:
        r = align(P, tk, j, min(len(tk), j + L + 8))
        if r and r['score'] >= 0.75 and r['first_ok'] and r['last_ok']: cands.append(r)
    groups = []
    for r in sorted(cands, key=lambda r: r['j0']):
        if groups and r['j0'] <= groups[-1]['j1']:
            if r['score'] > groups[-1]['score']: groups[-1] = r
        else: groups.append(r)
    for r in groups:
        r['w0'], r['w1'] = wi[r['j0']], MERGE_END.get(wi[r['j1']], wi[r['j1']])
        r['t0'], r['t1'] = W[r['w0']]['start'], W[r['w1']]['end']
        r['stumbles'] = stumbles(r['said'])
        r['diff'] = [(op, ' '.join(P[a:b]), ' '.join(r['said'][c:d])) for op, a, b, c, d in r['ops'] if op != 'equal']
    return groups

def pick(reads):
    """the LAST clean read; if every read has a stumble, the last one, flagged"""
    clean = [r for r in reads if not r['stumbles']]
    if clean: return clean[-1], (len(reads) - 1 - reads.index(clean[-1]))
    return (reads[-1], 0) if reads else (None, 0)

# ---------------------------------------------------------------- cutting
def cut_new(x, W, dbf, floor_thr, w0, w1):
    """exact sample cut of words w0..w1 of the new take: (start_s, end_s, lead_s, tail_s)"""
    t0, t1 = W[w0]['start'], W[w1]['end']
    prev = next((W[i] for i in range(w0 - 1, -1, -1) if W[i]['type'] == 'word'), None)
    nxt = next((W[i] for i in range(w1 + 1, len(W)) if W[i]['type'] == 'word'), None)
    s = t0 - LEAD
    if prev and s < prev['end'] + 0.01: s = max(prev['end'] + 0.01, t0 - LEAD) if t0 - prev['end'] > LEAD + 0.02 else (prev['end'] + t0) / 2
    s = min(s, t0 - MIN_LEAD) if (not prev or t0 - MIN_LEAD > prev['end']) else s
    hi = t1 + 0.35
    if nxt: hi = min(hi, nxt['start'] - 0.03)
    fa, fb = int((t1 - 0.02) / 0.005), int(hi / 0.005)
    e = None
    for f in range(fa, max(fa, fb - 3)):
        if (dbf[f:f + 4] < floor_thr).all(): e = f * 0.005 + 0.02; break
    if e is None:
        e = (fa + int(np.argmin(dbf[fa:max(fa + 1, fb)]))) * 0.005 if fb > fa else t1 + 0.02
    e = max(e, t1 + 0.01)
    return s, e, t0 - s, e - t1

def gate(y, words_rel, floor_db):
    """room tone between words -> silence (so its pauses match a gated first take). Speech, breaths and anything
    10 dB over the room stay; words are protected from 80 ms before to 120 ms after."""
    H = int(SR * 0.010); n = len(y) // H + 1
    e = db_frames(np.concatenate([y, np.zeros(n * H - len(y), np.float32)]), 0.010)
    keep = e > floor_db + 10
    for a, b in words_rel:
        keep[max(0, int((a - 0.08) / 0.01)):int((b + 0.12) / 0.01) + 1] = True
    # only close stretches of at least 60 ms
    g = np.ones(n, np.float32); k = 0
    while k < n:
        if keep[k]: k += 1; continue
        j = k
        while j < n and not keep[j]: j += 1
        if (j - k) * 0.010 >= 0.06: g[k:j] = 0.0
        k = j
    gs = np.repeat(g, H)[:len(y)]
    sm = np.convolve(gs, np.ones(480) / 480, mode='same')      # 10 ms ramps
    return (y * sm).astype(np.float32), float((g == 0).mean())

# ---------------------------------------------------------------- old lines (first take)
def old_line(lid, lines):
    y, sr = sf.read(f'{lines}/{lid}.wav', dtype='float32', always_2d=True)
    if sr != SR: sys.exit(f'{lines}/{lid}.wav is {sr} Hz, needs {SR}')
    return y[:, 0].copy()
def old_phrase_span(LWl, phrase):
    """phrase -> (word index a, word index b) in the old line's word list, or None"""
    ws = [w for w in LWl['words'] if w['type'] == 'word']
    tk, wi = [], []
    for i, w in enumerate(ws):
        for t in raw_tokens(w['w']): tk.append(t); wi.append(i)
    tk, wi = merge(tk, wi)
    P = toks(phrase); best = None
    for j in range(len(tk)):
        if tk[j] not in P[:2]: continue
        r = align(P, tk, j, min(len(tk), j + len(P) + 8))
        if r and r['score'] >= 0.6 and r['first_ok'] and r['last_ok'] and (best is None or r['score'] > best['score']): best = r
    if not best: return None
    return wi[best['j0']], wi[best['j1']], ws, best

# ---------------------------------------------------------------- main
def main():
    global G
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ('take', 'words', 'units', 'lines', 'line-words', 'out'): ap.add_argument('--' + k, required=True)
    ap.add_argument('--names'); ap.add_argument('--old-take'); ap.add_argument('--gain-db', type=float, required=True)
    ap.add_argument('--apply', action='store_true'); ap.add_argument('--no-gate', action='store_true')
    ap.add_argument('--only'); ap.add_argument('--pregain', type=float, help='force the pre-gain in dB')
    a = ap.parse_args()
    if a.pregain is None and not a.old_take: ap.error('give --old-take (to measure the level) or --pregain')
    G = 10 ** (a.gain_db / 20)
    if a.names:
        N = json.load(open(a.names)); JOIN.update({(x, y): z for x, y, z in N.get('join', [])})
        ALIAS.update(N.get('alias', {})); DIGITS.update(N.get('digits', []))
    UNITS = json.load(open(a.units)); LINES = a.lines.rstrip('/')
    os.makedirs(f'{a.out}/lines_chain', exist_ok=True)
    x = load_mono(a.take)
    W = json.load(open(a.words)); W = W['words'] if isinstance(W, dict) else W
    W = [w for w in W if w.get('type') in ('word', 'audio_event')]
    tk, wi = tokenize_take(W)
    dbf = db_frames(x)
    # room level: the silence left at the start of the take (10 s is best) (else the quietest 5% of the take)
    first_word = next(w['start'] for w in W if w['type'] == 'word')
    lead_db = dbf[:int(min(first_word - 0.3, 9.5) / 0.005)] if first_word > 2 else np.array([])
    floor_db = float(np.median(lead_db)) if len(lead_db) > 100 else float(np.percentile(dbf, 5))
    floor_thr = max(floor_db + 8, -62.0)
    peak_new = float(np.abs(x).max())
    LW = json.load(open(a.line_words)); xo = np.zeros(0, np.float32)
    if a.old_take:
        xo, sr = sf.read(a.old_take, dtype='float32', always_2d=True); xo = xo[:, 0]
        if sr != SR: sys.exit(f'{a.old_take} is {sr} Hz, needs {SR}')
    units = [u for u in UNITS if not a.only or u['id'] in a.only.split(',')]
    rep = [f"# Re-record intake {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}", '',
           f"take: {a.take} ({len(x)/SR:.1f} s), words: {a.words} ({sum(w['type']=='word' for w in W)})",
           f"room {floor_db:.1f} dBFS (quiet below {floor_thr:.1f}), take peak {20*np.log10(peak_new+1e-12):.1f} dBFS"
           + (" CLIPPED: peaks at full scale" if peak_new > 0.98 else ''), '']
    # ---- 1. pick every phrase
    plan = []
    for u in units:
        new_only = set(u.get('new_only', [])); phrases = list(u['phrases'])
        extra = (u.get('variant') or {}).get('extra', [])
        rows = []
        for k, ph in enumerate(phrases + extra):
            reads = find_reads(ph, tk, wi, W)
            r, skipped = pick(reads)
            rows.append(dict(k=k, phrase=ph, reads=reads, r=r, skipped_after=skipped,
                             new_only=(k in new_only) or k >= len(phrases), extra=k >= len(phrases)))
        plan.append((u, rows))
    # ---- 2. one pre-gain: speech level of phrases read in both takes, old take vs new take
    po, pn = [], []
    for u, rows in plan:
        if u['id'] not in LW: continue
        for row in rows:
            if row['r'] is None or row['new_only']: continue
            sp = old_phrase_span(LW[u['id']], row['phrase'])
            if not sp: continue
            if not len(xo): continue
            ia, ib, ws, _ = sp
            to0 = ws[ia]['take_t0']; to1 = ws[ib]['take_t0'] + ws[ib]['t1'] - ws[ib]['t0']
            po.append(xo[T(to0 - 0.05):T(to1 + 0.05)]); pn.append(x[T(row['r']['t0'] - 0.05):T(row['r']['t1'] + 0.05)])
    if a.pregain is not None: pre = a.pregain; how = 'forced'
    elif po and sum(map(len, pn)) > 8 * SR:
        Lo, Ln = lufs(np.concatenate(po)), lufs(np.concatenate(pn)); pre = Lo - Ln
        how = f'first take {Lo:.1f} LUFS vs new {Ln:.1f} LUFS on {sum(map(len, pn))/SR:.0f} s read in both'
    else:
        pre = 7.0; how = 'DEFAULT +7 dB (too little speech read in both takes to measure: check by ear)'
    rep += [f"pre-gain {pre:+.2f} dB ({how}); then {'no gate' if a.no_gate else 'room gate'}; chain_lines.af() x {G:.4f}", '']
    gpre = 10 ** (pre / 20)
    # ---- 3. build every unit
    results = {}
    for u, rows in plan:
        uid = u['id']
        outs = [(uid, [r for r in rows if not r['extra']])]
        if u.get('variant') and any(r['r'] for r in rows if r['extra']):
            outs.append((u['variant']['id'], rows))
        for oid, rr in outs:
            res = build_unit(oid, u, rr, x, W, dbf, floor_db, floor_thr, gpre, LW, LINES, a.no_gate, a.out)
            results[oid] = res; rep += res['report']
    # ---- 4. write
    keep = {k: v for k, v in results.items() if v['ok']}
    json.dump({k: v['lw'] for k, v in keep.items()}, open(f'{a.out}/line_words_rr.json', 'w'), indent=1)
    summary = dict(take=a.take, words=a.words, pregain_db=pre, room_db=floor_db, units={k: dict(ok=v['ok'], dur=v.get('dur'),
                   dur_old=v.get('dur_old'), lufs=v.get('lufs'), lufs_old=v.get('lufs_old'), flags=v['flags']) for k, v in results.items()})
    json.dump(summary, open(f'{a.out}/intake.json', 'w'), indent=1)
    rep += ['', '## Summary', '', '| unit | ok | dur old -> new | LUFS old -> new | flags |', '|---|---|---|---|---|']
    for k, v in results.items():
        rep.append(f"| {k} | {'yes' if v['ok'] else 'NO'} | {v.get('dur_old') or '-'} -> {v.get('dur') or '-'} | "
                   f"{fmt(v.get('lufs_old'))} -> {fmt(v.get('lufs'))} | {'; '.join(v['flags']) or '-'} |")
    open(f'{a.out}/REPORT.md', 'w').write('\n'.join(rep) + '\n')
    print('\n'.join(rep[-len(results) - 3:]))
    if a.apply: apply(a.out, keep, LINES, a.line_words)

def fmt(v): return '-' if v is None or v != v else f'{v:.1f}'

def build_unit(oid, u, rows, x, W, dbf, floor_db, floor_thr, gpre, LW, LINES, no_gate, out):
    uid = u['id']; rep = [f"## {oid} (sheet line {u.get('sheet', '-')})", '']; flags = []
    have_old = uid in LW
    if have_old: yo = old_line(uid, LINES); LWl = LW[uid]
    # every phrase -> a source: new read, old line, or missing
    src = []
    for row in rows:
        r = row['r']
        if r is not None:
            src.append(('new', row))
            d = '; '.join(f"{op} '{p}' -> '{s}'" for op, p, s in r['diff']) or 'as on the sheet'
            rep.append(f"- NEW {r['t0']:.2f}-{r['t1']:.2f} s ({len(row['reads'])} reads, last clean used"
                       + (f", {row['skipped_after']} later read(s) skipped: stumble" if row['skipped_after'] else '') + f"): {d}")
            if r['stumbles']: flags.append(f"stumble kept in '{row['phrase'][:30]}...' ({', '.join(r['stumbles'])})")
            if row['skipped_after']: flags.append(f"later read of '{row['phrase'][:25]}...' had a stumble, earlier read used")
            if r['score'] < 0.9: flags.append(f"'{row['phrase'][:25]}...' said differently ({r['score']:.0%} of sheet words): check")
            continue
        sp = old_phrase_span(LWl, row['phrase']) if have_old and not row['new_only'] else None
        if sp:
            src.append(('old', row, sp)); rep.append(f"- OLD (not re-read): '{row['phrase'][:60]}...'")
        elif row['extra']:
            rep.append(f"- not read (optional long version): '{row['phrase'][:60]}...'")
        else:
            src.append(('missing', row)); rep.append(f"- MISSING: '{row['phrase']}'")
    if any(s[0] == 'missing' for s in src):
        flags.append('missing phrase: unit NOT written'); rep += ['', f'NOT WRITTEN: {flags[-1]}', '']
        return dict(ok=False, flags=flags, report=rep)
    if not any(s[0] == 'new' for s in src):
        if u.get('optional_unit'): rep += ['', 'not re-read (optional): unchanged', '']
        else: flags.append('not re-read: unchanged'); rep += ['', 'not re-read: unchanged', '']
        return dict(ok=False, flags=flags, report=rep)
    # group: consecutive new phrases read in one go -> one piece; consecutive old phrases -> one old slice
    pieces = []
    for s in src:
        if s[0] == 'new':
            r = s[1]['r']
            if pieces and pieces[-1]['kind'] == 'new' and contiguous(W, pieces[-1]['w1'], r['w0']):
                pieces[-1]['w1'] = r['w1']; pieces[-1]['last_text'] = s[1]['phrase']
            else: pieces.append(dict(kind='new', w0=r['w0'], w1=r['w1'], last_text=s[1]['phrase']))
        else:
            ia, ib, ws, _ = s[2]
            if pieces and pieces[-1]['kind'] == 'old' and pieces[-1]['ib'] + 1 == ia:
                pieces[-1]['ib'] = ib; pieces[-1]['last_text'] = s[1]['phrase']
            else: pieces.append(dict(kind='old', ia=ia, ib=ib, ws=ws, last_text=s[1]['phrase']))
    # render each piece in the chained domain with its word list (times relative to the piece)
    chunks, words, cur, prev_tail = [], [], 0.0, 0.0
    n_p = n_c = 0; gated = []
    for pi, p in enumerate(pieces):
        if p['kind'] == 'new':
            y, pw, lead, tail, gp, a_, b_ = render_new(p, x, W, dbf, floor_db, floor_thr, gpre, no_gate)
            gated.append(gp); n_p += a_; n_c += b_
        else:
            y, pw, lead, tail = slice_old(p, yo)
        if pi:
            k = punct(pieces[pi - 1]['last_text']); gap = SPL[k]
            sil = max(0.0, gap - prev_tail - lead); chunks.append(np.zeros(T(sil), np.float32)); cur += T(sil) / SR
        for w in pw: words.append(dict(w, t0=round(cur + w['t0'], 3), t1=round(cur + w['t1'], 3)))
        chunks.append(y); cur += len(y) / SR; prev_tail = tail
    yl = np.concatenate(chunks).astype(np.float32)
    sf.write(f'{out}/lines_chain/{oid}.wav', yl, SR, subtype='FLOAT')
    lw = dict(dur=round(len(yl) / SR, 3), words=words, src='rerecord')
    L = lufs(yl); res = dict(ok=True, lw=lw, dur=round(len(yl) / SR, 3), lufs=L, flags=flags)
    if have_old:
        res['dur_old'] = round(len(yo) / SR, 3); res['lufs_old'] = lufs(yo)
        if abs(L - res['lufs_old']) > 1.5: flags.append(f"level {L - res['lufs_old']:+.1f} LU vs the old line: listen")
    pk = float(np.abs(yl).max())
    if pk > 0.95: flags.append(f'peak {pk:.2f}')
    rep += ['', f"pieces: {' + '.join(p['kind'] for p in pieces)}; {len(yl)/SR:.2f} s"
            + (f" (old {res['dur_old']:.2f} s)" if have_old else '') + f"; {fmt(L)} LUFS" + (f" (old {fmt(res['lufs_old'])})" if have_old else '')
            + f"; room gated {np.mean(gated) if gated else 0:.0%} of new audio; breath pass {n_p} pauses, {n_c} clicks", '']
    return dict(res, report=rep)

def contiguous(W, a, b):
    return all(W[i]['type'] != 'word' for i in range(a + 1, b)) and b > a

def render_new(p, x, W, dbf, floor_db, floor_thr, gpre, no_gate):
    """one read (words w0..w1 of the new take) -> chained audio + relative word times"""
    ws = [i for i in range(p['w0'], p['w1'] + 1) if W[i]['type'] == 'word']
    # split at dead pauses (CAP -> TGT), play the rest exactly as recorded
    runs = [[ws[0]]]; kinds = []
    for i, j in zip(ws, ws[1:]):
        g = W[j]['start'] - W[i]['end']; k = punct(W[i]['text'])
        if g > CAP[k]: runs.append([j]); kinds.append((k, g))
        else: runs[-1].append(j)
    raw, rel, cur, lead0, prev_tail = [], [], 0.0, None, 0.0
    for ri, r in enumerate(runs):
        s, e, lead, tail = cut_new(x, W, dbf, floor_thr, r[0], r[-1])
        y = x[T(s):T(e)].copy() * gpre
        y[:384] *= ramp(min(384, len(y)))[:len(y[:384])]; y[-720:] *= ramp(720, False)[-len(y[-720:]):]
        if ri:
            k, g = kinds[ri - 1]; sil = max(0.0, min(TGT[k], g) - prev_tail - lead)
            raw.append(np.zeros(T(sil), np.float32)); cur += T(sil) / SR
        if lead0 is None: lead0 = lead
        for i in r: rel.append(dict(w=W[i]['text'], type='word', t0=round(cur + W[i]['start'] - s, 3), t1=round(cur + W[i]['end'] - s, 3),
                                    take_t0=W[i]['start'], src='rr'))
        raw.append(y.astype(np.float32)); cur += len(y) / SR; prev_tail = tail
    y = np.concatenate(raw)
    gp = 0.0
    if not no_gate: y, gp = gate(y, [(w['t0'], w['t1']) for w in rel], floor_db + 20 * np.log10(gpre))
    yc = (af(y) * G).astype(np.float32)[:len(y)]
    if len(yc) < len(y): yc = np.concatenate([yc, np.zeros(len(y) - len(yc), np.float32)])
    yc, n_p, n_c = breath_pass(yc, [(w['t0'], w['t1']) for w in rel])
    return yc, rel, lead0, prev_tail, gp, n_p, n_c

def slice_old(p, yo):
    """old phrases ia..ib of the old line, cut in the middle of the pauses around them"""
    ws = p['ws']; a, b = p['ia'], p['ib']
    s = 0.0 if a == 0 else (ws[a - 1]['t1'] + ws[a]['t0']) / 2
    e = len(yo) / SR if b == len(ws) - 1 else (ws[b]['t1'] + ws[b + 1]['t0']) / 2
    y = yo[T(s):T(e)].copy()
    if a: y[:240] *= ramp(240)
    if b < len(ws) - 1: y[-240:] *= ramp(240, False)
    rel = [dict(w, t0=round(w['t0'] - s, 3), t1=round(w['t1'] - s, 3)) for w in ws[a:b + 1]]
    return y, rel, ws[a]['t0'] - s, e - ws[b]['t1']

def apply(out, keep, LINES, line_words):
    """copy the new lines over the old ones; old files kept beside them"""
    bk = f'{LINES}_pre_rr'; os.makedirs(bk, exist_ok=True)
    LW = json.load(open(line_words)); lwb = line_words.replace('.json', '_pre_rr.json')
    if not os.path.exists(lwb): shutil.copy(line_words, lwb)
    for lid in keep:
        if os.path.exists(f'{LINES}/{lid}.wav') and not os.path.exists(f'{bk}/{lid}.wav'): shutil.copy(f'{LINES}/{lid}.wav', bk)
        shutil.copy(f'{out}/lines_chain/{lid}.wav', f'{LINES}/{lid}.wav'); LW[lid] = keep[lid]['lw']
    json.dump(LW, open(line_words, 'w'), indent=1)
    print('applied:', ', '.join(keep) or 'nothing')

if __name__ == '__main__':
    main()
