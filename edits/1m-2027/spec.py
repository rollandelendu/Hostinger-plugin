import json
B = [  # start, end, lines
 (1.58, 4.15, [('eyebrow', [('making',1.61),('me',1.87)]), ('big', [('$1M',2.17)]), ('italic', [('in',3.01),('2027',3.61)])]),
 (5.79, 7.25, [('eyebrow', [('only',5.82)]), ('big', [('2',6.13),('DAYS',6.36)]), ('italic', [('away.',6.63)])]),
 (9.99, 12.42, [('eyebrow', [('broke',10.02),('to',10.34)]), ('big', [('$500,000',10.60)]), ('italic', [('in',11.62),('a',11.74),('single',11.90),('year',12.24)])]),
 (24.80, 27.70, [('eyebrow', [('I',24.83),('need',24.93),('to',25.13),('make',25.27)]), ('big', [('$83,000',25.45)]), ('italic', [('a',26.19),('month.',26.23)])]),
 (27.70, 30.40, [('big', [('$2,800',27.73)]), ('italic', [('a',29.31),('week,',29.39)])]),
 (30.40, 32.52, [('big', [('$4,000',30.43)]), ('italic', [('a',31.03),('day,',31.13)])]),
 (32.52, 34.58, [('big', [('$167',32.55)]), ('italic', [('an',33.69),('hour,',33.83)])]),
 (34.58, 37.20, [('big', [('$2.07',34.61)]), ('italic', [('per',36.15),('minute',36.41)])]),
 (37.22, 41.80, [('big', [('0.46¢',37.25)]), ('italic', [('every',40.61),('second.',41.07)])]),
 (47.87, 49.30, [('eyebrow', [('we',47.90),('fail',48.10)]), ('big', [('IN',48.38),('PUBLIC',48.54)])]),
 (52.29, 53.85, [('eyebrow', [('from',52.32)]), ('big', [('DAY',52.62),('0',52.94)])]),
 (53.87, 55.52, [('eyebrow', [('you',53.90),('already',54.36),('have',54.66),('the',54.88)]), ('big', [('BLUEPRINT',55.00)])]),
 (59.41, 60.85, [('eyebrow', [('we',59.44),('need',59.56),('a',59.74)]), ('big', [('PLAN',59.82)]), ('italic', [('of',60.05),('attack.',60.15)])]),
 (67.76, 70.20, [('eyebrow', [('our',67.79)]), ('big', [('$1M',68.23)]), ('italic', [('plan.',69.53)])]),
]
blocks = [{'start': s, 'end': e, 'lines': [[st, [list(w) for w in ws]] for st, ws in L]} for s, e, L in B]
zoom = []
for b in blocks:
    t = next(w[1] for st, ws in b['lines'] if st == 'big' for w in ws)
    zoom.append([t, b['end'], 1.07, 1.09])
spec = {'block_center_y': 1230, 'caption_y': 1560, 'zoom_anchor': [540, 960], 'scrim': [880, 1560, 0.5],
        'cash_words': ['$1M', '$500,000', '$83,000'], 'cta_words': [], 'blocks': blocks, 'zoom': zoom}
json.dump(spec, open('spec_base.json', 'w'), indent=1)
json.dump({'segments': []}, open('empty_tx.json', 'w'))
print(len(blocks), 'blocks')
