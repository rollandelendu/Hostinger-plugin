import json, re
d = json.load(open('a.json'))
W = [w for s in d['segments'] for w in s['words'] if 'start' in w]
SEGEND = [(s['start'], s['end']) for s in d['segments']]
norm = lambda x: re.sub(r"[^a-z0-9']", '', x.lower())
EXC = [(0, 4.83), (12.80, 14.90), (15.80, 22.36), (39.03, 47.58), (90.02, 97.80)]   # opener, save, cards
def excluded(t): return any(a <= t < b for a, b in EXC)
# block spec: (search_from, [(style, [display or (display, match)])], tension)
B = [
 (5.0,  [('eyebrow', ['That', 'is', 'complete', 'utter']), ('big', [('NONSENSE.', 'nonsense')])], {'type': 'dropout', 'boom': True}),
 (9.2,  [('eyebrow', ['thinking', 'about', 'buying', ('bales', 'bills'), 'from']), ('big', [('PAKISTAN?', 'pakistan')])], None),
 (22.5, [('eyebrow', ['Bullshit', 'number']), ('big', [('ONE.', 'one')])], None),
 (24.1, [('italic', ['Yes,', 'you', 'absolutely', 'do.'])], None),
 (26.3, [('eyebrow', ['you', 'just', "don't", 'know']), ('italic', ['what', 'to', 'ask', 'for.'])], None),
 (33.0, [('eyebrow', ['exposed', 'their', 'real']), ('big', [('WHOLESALE', 'wholesale')]), ('italic', ['prices.'])], {'type': 'filter', 'from': 30.3}),
 (47.7, [('eyebrow', ['Bullshit', 'number']), ('big', [('TWO.', 'two')])], None),
 (52.0, [('eyebrow', ['what', 'I', 'call', 'the']), ('big', [('FINESSE', 'finesse')]), ('italic', ['bus.'])], {'type': 'riser', 'riser': 'long', 'from': 50.0}),
 (60.6, [('eyebrow', ['how', 'many', 'times', 'have', 'you', 'been', 'to']), ('big', [('COSTCO?', 'costco')])], None),
 (65.6, [('italic', ['Exactly', 'my', 'point.'])], None),
 (70.0, [('eyebrow', ['you', 'are', 'not', 'an']), ('big', [('INSIDER', 'insider')])], {'type': 'dropout'}),
 (76.1, [('eyebrow', ['your', 'price', 'is', 'definitely']), ('big', [('HIGHER', 'higher')])], None),
 (83.0, [('eyebrow', ['so', 'they', "don't"]), ('big', [('LOW', 'low'), ('BALL', 'ball')]), ('italic', ['themselves.'])], None),
 (97.8, [('eyebrow', ['Bullshit', 'number']), ('big', [('THREE.', 'three')])], {'type': 'filter', 'from': 97.85, 'boom': True}),
 (101.0,[('eyebrow', ['the', 'load', 'originates', 'from', 'the']), ('big', [('UK', 'uk')])], None),
 (110.6,[('eyebrow', ['pay', 'for']), ('big', [('FREIGHT', 'freight')])], None),
 (121.2,[('eyebrow', ['customs', 'and']), ('big', [('CLEARANCE', 'clearance')]), ('italic', ['fees,'])], None),
 (132.6,[('eyebrow', ['so', 'we', 'have', 'our']), ('big', [('TRUCKING', 'trucking')])], None),
 (136.0,[('eyebrow', ['they', 'pay', 'for']), ('big', [('LABOR', 'labor')]), ('italic', ['to', 'sort', 'the', 'load'])], None),
 (148.3,[('eyebrow', ['the', 'only', 'way', 'to', 'arrive', 'at']), ('big', [('PROFIT', 'profit')])], {'type': 'dropout'}),
 (180.0,[('eyebrow', ['pass', 'all', 'of', 'your', 'costs', 'to', 'your']), ('big', [('CUSTOMER', 'customer')]), ('italic', ['and', 'mark', 'it', 'up.'])], None),
 (188.4,[('eyebrow', ['that', 'markup', 'is', 'your']), ('big', [('PROFIT', 'profit')])], None),
 (192.3,[('eyebrow', ['here', 'comes', 'the']), ('big', [('BUYER', 'buyer')])], {'type': 'filter', 'from': 190.4}),
 (200.1,[('eyebrow', ['pay', 'for']), ('big', [('FREIGHT', 'freight')]), ('italic', ['again'])] if False else [('eyebrow', ['pay', 'for', 'freight']), ('italic', ['from', 'Pakistan', 'to', 'the', 'UK.'])], None),
 (226.0,[('eyebrow', ['pass', 'all', 'of', 'that', 'cost', 'over', 'to', 'his', 'own']), ('big', [('CUSTOMERS', 'customers')])], None),
 (271.4,[('eyebrow', ['if', 'we', 'stop', 'it', 'at', 'just']), ('big', [(str(i), str(i)) for i in range(1, 10)])], {'type': 'dropout'}),
 (281.0,[('eyebrow', ['the', 'actual', 'cost', 'is', 'already']), ('big', [('SO', 'so'), ('HIGH', 'high')])], None),
 (291.0,[('eyebrow', ['that', 'makes', 'the', 'items', 'to']), ('big', [('SIT', 'sit')]), ('italic', ['and', 'not', 'sell'])], None),
 (307.2,[('eyebrow', ['some', 'of', 'you', 'are', 'having']), ('big', [('THIN', 'thin')]), ('italic', ['margins,'])], {'type': 'riser', 'riser': 'long', 'from': 307.2, 'boom': True}),
 (317.6,[('eyebrow', ["here's", 'a', 'simple']), ('big', [('FIX.', 'fix')])], None),
 (319.4,[('eyebrow', ['buy', 'from', 'sources']), ('big', [('CLOSEST', 'closest')]), ('italic', ['to', 'you'])], None),
 (321.5,[('eyebrow', ['suppliers', 'with', 'the']), ('big', [('LOWEST', 'lowest')]), ('italic', ['cost.'])], None),
 (325.0,[('eyebrow', ['ask', 'them', 'where', 'the', 'load']), ('italic', ['originated', 'from.'])], None),
 (333.8,[('eyebrow', ['I', 'want', 'you', 'to', 'do', 'the']), ('big', [('MATH', 'math')])], {'type': 'filter', 'from': 331.0}),
 (345.8,[('italic', ['You', "don't", 'want', 'to', 'touch', 'it.'])], None),
 (352.5,[('eyebrow', ['the', 'price', 'of', 'the', 'load', 'is', 'going', 'to', 'be', 'much']), ('big', [('LOWER', 'lower')])], None),
 (362.0,[('eyebrow', ['you', 'also', 'get', 'to', 'save', 'on']), ('big', [('FREIGHT', 'freight')])], None),
 (371.3,[('eyebrow', ['keep', 'your', 'margins']), ('big', [('HEALTHY', 'healthy')])], None),
 (376.8,[('eyebrow', ["I've", 'sold', 'over']), ('big', [('9M', '9')]), ('italic', ['pounds', 'of', 'used', 'clothing'])], {'type': 'dropout', 'boom': True}),
 (382.0,[('eyebrow', ['hit', 'the']), ('big', [('FOLLOW', 'follow')]), ('italic', ['button'])], None),
]
italic_fix = {'clothing': 'use-colding'}
def find(word, after):
    m = norm(word)
    for i, w in enumerate(W):
        if w['start'] >= after - 0.05:
            nw = norm(w['word'])
            if nw == m or (m == 'used' and nw.startswith('use')) or (m == 'clothing' and 'colding' in nw) or (m == '9' and nw.startswith('9')):
                return i
    raise SystemExit(f'not found: {word} after {after}')
blocks, tension = [], []
for frm, lines, ten in B:
    after = frm; out = []; first_big = None
    for style, ws in lines:
        items = []
        for x in ws:
            disp, match = (x, x) if isinstance(x, str) else x
            if disp in ('used', 'clothing') and match == disp: pass
            i = find(match, after)
            t = W[i]['start']; after = t + 0.01
            if match == 'clothing' and 'colding' in norm(W[i]['word']):   # merged "use-colding": 'used' and 'clothing' share one word
                t = W[i]['start'] + 0.25
            items.append([disp, round(t, 3)])
            if style == 'big' and first_big is None: first_big = t
        out.append([style, items])
    blocks.append({'start': round(out[0][1][0][1] - 0.03, 3), 'lines': out, '_last': after, '_big': first_big})
    if ten:
        x = dict(ten); x['t'] = round(first_big if first_big else out[-1][1][0][1], 3); tension.append(x)
# ends: end of the sentence containing the last word (+0.35), capped by next block / exclusion windows
for k, b in enumerate(blocks):
    last = b['_last']
    se = next((e for s, e in SEGEND if s <= last <= e + 0.05), last + 0.8)
    end = min(max(se + 0.35, last + 0.9), last + 2.2)
    if k + 1 < len(blocks): end = min(end, blocks[k + 1]['start'] - 0.02)
    for a, _ in EXC:
        if b['start'] < a < end: end = a
    b['end'] = round(end, 3)
for b in blocks:
    assert not excluded(b['start']), b
# zoom: punch on each big word, slow push elsewhere; 1.0 inside exclusion windows
punches = sorted((b['_big'], b['end']) for b in blocks if b['_big'])
strong = {t['t'] for t in tension}
zoom = []; cur = 0.0
cuts = sorted([(t, e, 'p') for t, e in punches] + [(a, b, 'x') for a, b in EXC])
for a, e, kind in cuts:
    if a > cur + 0.05: zoom.append([round(cur, 3), round(a, 3), 1.0, 1.04])
    if kind == 'p':
        s = 1.22 if round(a, 3) in strong else 1.13
        zoom.append([round(a, 3), round(e, 3), s, s + 0.015])
    cur = max(cur, e)
zoom.append([round(cur, 3), 386.4, 1.0, 1.06])
for b in blocks: b.pop('_last'); b.pop('_big')
# transcript for captions: drop words inside excluded windows (Jacob's reel / save screen)
d2 = {'segments': [{'start': s['start'], 'end': s['end'], 'words': [w for w in s['words'] if 'start' in w and not excluded(w['start'])]} for s in d['segments']]}
json.dump(d2, open('a_ff.json', 'w'))
spec = {'block_center_y': 420, 'caption_y': 1330, 'zoom_anchor': [540, 700], 'scrim': [0, 860, 0.45],
        'word_fixes': {'clawed': 'Claude', 'bills': 'bales', 'use-colding': 'used clothing', 'use-colding.': 'used clothing', 'axis': 'ACCESS'},
        'music': 'music.wav', 'music_db': -6, 'cash_words': [], 'cta_words': ['FOLLOW'],
        'blocks': blocks, 'zoom': zoom, 'tension': tension}
json.dump(spec, open('spec.json', 'w'), indent=1)
for b in blocks:
    print(f"{b['start']:7.2f}-{b['end']:7.2f}  " + ' | '.join(st[0].upper() + ':' + ' '.join(w for w, _ in ws) for st, ws in b['lines']))
print('tension', [(t['t'], t['type']) for t in tension])
