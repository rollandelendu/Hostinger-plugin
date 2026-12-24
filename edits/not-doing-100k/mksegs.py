import json
words=[w for s in json.load(open('out/a.json'))['segments'] for w in s['words'] if 'start' in w]
fix=[dict(w,start=w['start']+568,end=w['end']+568) for s in json.load(open('out2/seg.json'))['segments'] for w in s['words'] if 'start' in w]
words=[w for w in words if not (590<w['start']<603)]+[w for w in fix if 590<w['start']<603]
words.sort(key=lambda w:w['start'])
TAKES=[(135.4,142.6),(233.6,248.6),(264.2,266.7),(348.0,356.6),(403.5,413.3),(541.3,553.4),(563.6,570.25),(595.1,602.5),(618.0,626.4),(694.7,704.8),(756.6,766.4)]
segs=[];txt=[]
for a,b in TAKES:
    ws=[w for w in words if w['start']>=a and w['end']<=b+0.3]
    txt.append(' '.join(w['word'] for w in ws))
    prev=[w for w in words if w['end']<=ws[0]['start']-0.01]; nxt=[w for w in words if w['start']>=ws[-1]['end']+0.01]
    ph=[[ws[0]]]
    for p,w in zip(ws,ws[1:]):
        (ph.append([w]) if w['start']-p['end']>0.35 else ph[-1].append(w))
    for i,p in enumerate(ph):
        gb = p[0]['start']-(ph[i-1][-1]['end'] if i else (prev[-1]['end'] if prev else 0))
        ga = (ph[i+1][0]['start'] if i+1<len(ph) else (nxt[0]['start'] if nxt else 1e9))-p[-1]['end']
        segs.append((round(p[0]['start']-min(0.08,gb/2),3), round(p[-1]['end']+min(0.18,ga/2),3)))
open('segs.txt','w').write(''.join(f'{s} {e}\n' for s,e in segs))
print(len(segs),'segments, total',round(sum(e-s for s,e in segs),2),'s')
for t in txt: print('-',t)
