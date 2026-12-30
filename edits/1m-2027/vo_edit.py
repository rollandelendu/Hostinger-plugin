import json, subprocess, numpy as np
d = json.load(open('txa/vo.json'))
W = [w for s in d['segments'] for w in s['words'] if 'start' in w]
fix = {'cloud': 'Claude', 'cloud.': 'Claude.', 'later': 'lit a', 'The': 'Then'}
sr = 48000
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','src/vo.m4a','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout, np.float32)
def rms(t0,t1):
    x=a[int(t0*sr):int(t1*sr)]; return 20*np.log10(np.sqrt((x**2).mean())+1e-9) if len(x) else -99
keep=[]; t=max(0,W[0]['start']-0.35)   # lead-in
prev=None
for w in W:
    if prev is not None:
        g = w['start']-prev['end']
        if g > 0.5:
            sent = prev['word'][-1] in '.?!,'
            want = 0.42 if sent else 0.3
            c0 = prev['end']+0.16; c1 = w['start']-(want-0.16)
            # only cut if quiet
            if c1 > c0 + 0.05 and rms(c0,c1) < -45:
                keep.append((t,c0)); t=c1
    prev=w
keep.append((t, W[-1]['end']+0.6))
# map
def mp(x):
    acc=0
    for s,e in keep:
        if x < s: return acc
        if x <= e: return acc + x - s
        acc += e - s
    return acc
out=[]
for w in W:
    out.append({'word': fix.get(w['word'], w['word']) if not (w['word']=='The' and w['start']<19) else 'Then', 'start': round(mp(w['start']),3), 'end': round(mp(w['end']),3)})
for w in out:
    if w['word'] in ('cloud','cloud.'): w['word']='Claude'
json.dump(out, open('words.json','w'), indent=0)
f=''.join(f"[0:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS[a{i}];" for i,(s,e) in enumerate(keep))
f+=''.join(f'[a{i}]' for i in range(len(keep)))+f'concat=n={len(keep)}:v=0:a=1[o]'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i','src/vo.m4a','-filter_complex',f,'-map','[o]','-ar','48000','-ac','2','vo_t.wav'],check=True)
print('cuts',len(keep)-1,'len',round(sum(e-s for s,e in keep),2))
print(' '.join(f"{w['word']}@{w['start']:.2f}" for w in out))
