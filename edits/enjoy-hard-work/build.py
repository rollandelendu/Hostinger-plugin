import json, re, sys
d = json.load(open('c.json'))
W = [w for s in d['segments'] for w in s['words'] if 'start' in w]
SEGEND = [(s['start'], s['end']) for s in d['segments']]
norm = lambda x: re.sub(r"[^a-z0-9+']", '', x.lower())
DUR = 61.133
B = [
 (3.3,  [('eyebrow', ['obsessed', 'with', 'working']), ('big', [('HARD,', 'hard')]), ('italic', [("they'd", 'they'), ('wear', 'be'), ('it', 'wearing'), 'like', 'a', 'badge.'])], None),
 (6.2,  [('eyebrow', ['I', "don't", 'want', 'to', 'work']), ('big', [('HARD.', 'hard')])], None),
 (9.0,  [('eyebrow', ['I', 'want', 'to', 'work']), ('big', [('SOFT,', 'soft')]), ('italic', ['dude.'])], {'type': 'dropout', 'boom': True}),
 (13.7, [('eyebrow', ['I', 'want', 'to', 'come']), ('big', [('LAST.', 'last')])], {'type': 'filter', 'from': 10.69}),
 (18.0, [('eyebrow', ['working', 'hard', 'equals']), ('big', [('MORE', 'more'), ('MONEY?', 'money')])], None),
 (21.8, [('eyebrow', ['the', 'richest', 'man', 'alive', 'would', 'probably', 'be', 'some']), ('big', [('WAREHOUSE', 'warehouse')]), ('italic', ['employee'])], None),
 (25.4, [('eyebrow', ['who', 'works']), ('big', [('80+', '80')]), ('italic', ['hours', 'a', 'week'])], {'type': 'riser', 'riser': 'long', 'from': 21.7}),
 (27.5, [('eyebrow', ['at']), ('big', [('2', 'two')]), ('italic', ['different', 'warehouse', 'jobs.'])], None),
 (30.5, [('eyebrow', ["it's", 'a', 'South', 'African']), ('big', [('NERD', 'nerd')])], {'type': 'dropout', 'boom': True}),
 (34.9, [('eyebrow', ['fun', 'toys', 'like']), ('big', [('FLYING', 'flying'), ('CARS', 'cars')]), ('italic', ['and', 'space', 'rockets.'])], None),
 (38.9, [('italic', ['Like', 'what?'])], None),
 (42.5, [('eyebrow', ['I', 'salute', 'your']), ('big', [('HARD', 'hard'), ('WORK.', 'work')])], {'type': 'filter', 'from': 40.0}),
 (49.2, [('italic', ['But', 'it', "doesn't", 'have', 'to', 'be', 'that', 'way.'])], None),
 (53.8, [('eyebrow', ['DM', 'me', 'the', 'word']), ('big', [('HOW', 'how')])], {'type': 'riser', 'riser': 'long', 'from': 51.6}),
 (55.9, [('eyebrow', ['exactly', 'how', 'I']), ('big', [('WORK', 'work'), ('SOFT', 'soft')]), ('italic', ['selling', 'the', 'same', 'used', 'clothing', 'as', 'you.'])], None),
 (60.4, [('italic', ['Pause.'])], None),
]
def find(word, after):
    m = norm(word)
    for i, w in enumerate(W):
        if w['start'] >= after - 0.05 and norm(w['word']) == m: return i
    raise SystemExit(f'not found: {word} after {after}')
blocks, tension = [], []
for frm, lines, ten in B:
    after = frm; out = []; first_big = None
    for style, ws in lines:
        items = []
        for x in ws:
            disp, match = (x, x) if isinstance(x, str) else x
            i = find(match, after); t = W[i]['start']; after = t + 0.01
            items.append([disp, round(t, 3)])
            if style == 'big' and first_big is None: first_big = t
        out.append([style, items])
    blocks.append({'start': round(out[0][1][0][1] - 0.03, 3), 'lines': out, '_last': after, '_big': first_big})
    if ten:
        x = dict(ten); x['t'] = round(first_big if first_big else out[-1][1][0][1], 3); tension.append(x)
for k, b in enumerate(blocks):
    last = b['_last']
    se = next((e for s, e in SEGEND if s <= last <= e + 0.05), last + 0.8)
    end = min(max(se + 0.35, last + 0.9), last + 2.2)
    li = max(i for i, w in enumerate(W) if w['start'] < last)   # last word of the block
    for j in range(li + 1, len(W)):                             # next sentence start
        if W[j - 1]['word'].rstrip()[-1:] in '.?!' and W[j]['start'] > last:
            end = min(end, max(W[j]['start'] - 0.04, last + 0.6)); break
    if k + 1 < len(blocks): end = min(end, blocks[k + 1]['start'] - 0.02)
    b['end'] = round(min(end, DUR + 1), 3)
strong = {t['t'] for t in tension}
zoom = []; cur = 0.0
for b in blocks:
    a = b['_big'] or b['lines'][0][1][0][1]; e = b['end']
    if a > cur + 0.05: zoom.append([round(cur, 3), round(a, 3), 1.0, 1.04])
    s = 1.22 if round(a, 3) in strong else (1.13 if b['_big'] else 1.08)
    zoom.append([round(a, 3), round(e, 3), s, s + 0.015]); cur = e
if cur < DUR: zoom.append([round(cur, 3), DUR + 1, 1.0, 1.04])
for b in blocks: b.pop('_last'); b.pop('_big')
# captions transcript: fix "they be wearing" -> "they'd wear it"
for s in d['segments']:
    for w in s['words']:
        if 'start' in w and 4.5 < w['start'] < 5.2:
            w['word'] = {'they': "they'd", 'be': 'wear', 'wearing': 'it'}.get(w['word'], w['word'])
json.dump(d, open('c_ff.json', 'w'))
spec = {'block_center_y': 400, 'caption_y': 1470, 'zoom_anchor': [540, 720], 'scrim': [0, 860, 0.45],
        'word_fixes': {'axis': 'ACCESS'}, 'music': 'music.wav', 'music_db': float(sys.argv[1]), 'cash_words': [], 'cta_words': ['HOW'],
        'swish_words': ['Pause.', 'Like', 'But'], 'blocks': blocks, 'zoom': zoom, 'tension': tension}
json.dump(spec, open('spec.json', 'w'), indent=1)
for b in blocks: print(f"{b['start']:6.2f}-{b['end']:6.2f}  " + ' | '.join(st[0].upper() + ':' + ' '.join(w for w, _ in ws) for st, ws in b['lines']))
print('tension', [(t['t'], t['type']) for t in tension])
