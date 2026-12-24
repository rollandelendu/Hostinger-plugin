import json
words=[w for s in json.load(open('out/a.json'))['segments'] for w in s['words'] if 'start' in w]
TAKES=[(70.5,83.1),(224.9,233.8),(262.6,267.0),(346.2,351.4),(395.0,402.8),(516.2,536.3),(582.4,587.6)]
segs=[];txt=[]
for a,b in TAKES:
    ws=[w for w in words if w['start']>=a and w['end']<=b]
    txt.append(' '.join(w['word'] for w in ws))
    # phrases split at internal gaps > 0.35
    ph=[[ws[0]]]
    for p,w in zip(ws,ws[1:]):
        (ph.append([w]) if w['start']-p['end']>0.35 else ph[-1].append(w))
    for i,p in enumerate(ph):
        gb = p[0]['start']-(ph[i-1][-1]['end'] if i else p[0]['start']-0.5)
        ga = (ph[i+1][0]['start'] if i+1<len(ph) else p[-1]['end']+0.5)-p[-1]['end']
        segs.append((round(p[0]['start']-min(0.08,gb/2),3), round(p[-1]['end']+min(0.18,ga/2),3)))
open('segs.txt','w').write(''.join(f'{s} {e}\n' for s,e in segs))
print(len(segs),'segments, total',round(sum(e-s for s,e in segs),2),'s')
for t in txt: print('-',t)
