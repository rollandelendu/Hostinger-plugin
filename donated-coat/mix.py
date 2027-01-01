"""Foley from events.json + an original 128 bpm music-hall march (sampled instruments). Writes out/mix.wav, 48 kHz stereo."""
import json, os, sys
import numpy as np, soundfile as sf
LIB = os.environ.get('LIB', os.path.expanduser('~/lemo-opuscar')); sys.path.insert(0, LIB)
from core.audio import sampler as S
from core.audio.sfx import SR, bp, lp, hp, add, limit, whoosh, thump
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(f'{HERE}/events.json')); N = int(D['dur']*SR); rng = np.random.default_rng(11); S.seed(4)
ns = lambda d: rng.standard_normal(int(d*SR)); tx = lambda n: np.arange(n)/SR
def ar(n, a, r):
    e = np.ones(n); a, r = int(a*n), int(r*n); e[:a] = np.linspace(0, 1, a)**1.5; e[n-r:] = np.linspace(1, 0, r)**2; return e
def nz(x): return x/(np.abs(x).max()+1e-9)
def slide(d): x = bp(ns(d), 800, 5200); g = lp(np.abs(ns(d)), 120, 1); return nz(x*(.5+g/g.max())*ar(len(x), .1, .5))
def pat(): x = ns(.09); t = tx(len(x)); return nz(lp(hp(x*np.exp(-t/.012), 180), 3800)+.5*np.sin(2*np.pi*95*t)*np.exp(-t/.03))
def slap(): x = ns(.07); t = tx(len(x)); return nz(hp(x*np.exp(-t/.006), 900)+.8*lp(ns(.07)*np.exp(-t/.02), 600))
def ring(f, d, parts): t = tx(int(d*SR)); return nz(sum(a*np.sin(2*np.pi*f*m*t+i)*np.exp(-t/(q*d)) for i, (m, q, a) in enumerate(parts)))
def key(): x = ns(.05); t = tx(len(x)); return nz(bp(x, 1800, 7000)*np.exp(-t/.004)+.5*lp(ns(.05), 900)*np.exp(-t/.012))
def snip():
    x = bp(ns(.20), 2500, 9500); t = tx(len(x)); sh = np.exp(-((t-.05)/.035)**2)*(.6+.4*np.sin(2*np.pi*60*t)); r = np.zeros(len(x)); c = ring(3300, .12, ((1,.25,1),(1.62,.2,.7),(2.4,.15,.4))); k = int(.075*SR); r[k:k+len(c)] = c[:len(r)-k]
    return nz(nz(x*sh)+.55*r)
def tear(d): x = bp(ns(d), 900, 7500); g = (rng.random(len(x)) > .985)*rng.random(len(x)); g = lp(g, 300, 1); return nz(x*(g/g.max()+.15)*ar(len(x), .08, .35))
def flutter(d): x = bp(ns(d), 1000, 6000); return nz(x*np.clip(np.sin(2*np.pi*13*tx(len(x))), 0, 1)**3*ar(len(x), .05, .4))
def whistle():
    t = tx(int(.75*SR)); v = 1+.004*np.sin(2*np.pi*5*t); x = sum(a*np.sin(2*np.pi*f*t*v) for f, a in ((415, 1), (523, .8), (622, .6), (1245, .15)))+.5*bp(rng.standard_normal(len(t)), 500, 2500); return nz(x*ar(len(t), .12, .35))
fx = np.zeros((N, 2))
for e in D['ev']:
    t, k, g, p = e['t'], e['type'], e.get('g', 1), e.get('pan', 0)
    if k == 'whoosh': add(fx, lp(whoosh(round(e['d'], 2), 1), 4500), t, .16*g, p)
    elif k == 'thud': add(fx, thump(1, 62), t, .75); add(fx, pat(), t, .5); add(fx, lp(whoosh(.3, 1), 1200), t, .2)
    elif k == 'pat': add(fx, pat(), t, .30*g, p)
    elif k == 'slide': add(fx, slide(e['d']), t, .20)
    elif k == 'slap': add(fx, slap(), t, .42*g, .15); add(fx, thump(1, 110)[:4000]*np.linspace(1, 0, 4000), t, .16*g)
    elif k == 'key': add(fx, key(), t, .26, -.1)
    elif k == 'bell': add(fx, ring(2350, .9, ((1,.35,1),(2.4,.2,.4),(3.9,.1,.2))), t, .14, .2)
    elif k == 'hook': add(fx, ring(1900, .3, ((1,.25,1),(1.63,.2,.7),(2.9,.12,.5))), t, .20, 0); add(fx, slide(.25), t, .15)
    elif k == 'whistle': add(fx, whistle(), t, .13, -.3)
    elif k == 'sea': x = lp(ns(e['d']), 900); m = .6+.4*np.sin(2*np.pi*.8*tx(len(x))); add(fx, nz(x*m*ar(len(x), .2, .3)), t, .07)
    elif k == 'tick': add(fx, ring(2600, .06, ((1,.2,1),(2.3,.1,.5))), t, .35)
    elif k == 'snip': add(fx, snip(), t-.05, .55)
    elif k == 'flutter': [add(fx, flutter(.45), t+j*.05, .09, (j-4)/5) for j in range(8)]
    elif k == 'tear': add(fx, tear(e['d']), t, .5, .25); [add(fx, tear(.16), t+.12*j, .22, .1*j) for j in range(4)]
    elif k == 'stamp': add(fx, thump(1, 52), t, 1.0); add(fx, slap(), t, .7); add(fx, thump(1, 140), t, .35)
r = lp(rng.standard_normal(N), 400)*.004; fx += np.stack([r, np.roll(r, 997)], 1)

B = 60/128; ev = []
def E(b, i, p, d=.3, v=.5, pan=0, g=.7): ev.append((b*B, i, p, d, v, pan, g))
MAJ = {'F': (41, 48, (60, 65, 69)), 'C': (36, 43, (58, 64, 67)), 'Dm': (38, 45, (57, 62, 65)), 'Gm': (43, 38, (58, 62, 67)), 'A': (45, 40, (57, 61, 64)), 'Bb': (46, 41, (58, 62, 65))}
def oom(b0, n, chords, v=.55):
    for k in range(n):
        lo, hi, tri = MAJ[chords[k//2 % len(chords)]]; b = b0+k
        if k % 2 == 0: E(b, 'tuba_stac', lo if k % 4 == 0 else hi, .28, v, -.1, .8); E(b, 'contrabass_pizz', lo, .3, v, -.1, .55)
        else: [E(b+.01*i, 'violins_pizz', p, .25, v*.85, .25-.1*i, .6) for i, p in enumerate(tri)]
def mel(inst, notes, v=.5, pan=.15, g=.6): [E(b, inst, p, d*B*.9, v, pan, g) for b, p, d in notes]
# 1  the coat lands on beat 1; a light march
E(1, 'timpani', 41, 1.0, .75, 0, .9); oom(1, 7, ['F', 'F', 'C', 'F'])
mel('bassoon_stac', [(2, 53, .5), (2.5, 57, .5), (3, 60, .5), (4, 58, .5), (4.5, 57, .5), (5, 55, .5), (6, 57, .5), (6.5, 55, .5), (7, 53, .5)], .5, -.2, .65)
# 2  the hopeful tune, clarinet
oom(8, 7, ['F', 'Bb', 'C', 'F'], .55)
mel('clarinet_stac', [(8, 72, .5), (8.5, 74, .5), (9, 77, .5), (10, 74, .5), (10.5, 72, .5), (11, 70, .5), (12, 72, .5), (12.5, 76, .5), (13, 79, .5), (14, 77, .5), (14.5, 81, .4)], .6, .15, .7)
for b, p in ((8.25, 84), (8.5, 89), (8.75, 93)): E(b, 'xylophone', p, .2, .5, .3, .5)
# beats 15–16: out. 3  the same march turned to D minor, woodblock like the blades
for k in range(9): E(16+k, 'woodblock', None, None, .45 if k % 2 == 0 else .3, -.25, .5)
oom(16, 9, ['Dm', 'Gm', 'A', 'Dm'], .6)
mel('bassoon_stac', [(16, 50, .5), (16.5, 53, .5), (17, 57, .5), (18, 56, .5), (18.5, 57, .5), (19, 58, .5), (20, 57, .5), (20.5, 55, .5), (21, 53, .5), (22, 52, .5), (22.5, 50, .5), (23, 49, .5), (24, 49, .4), (24.5, 45, .4)], .6, -.2, .75)
for b, p in ((19.5, 74), (19.75, 77), (20, 81), (22, 81), (22.25, 77), (22.5, 73)): E(b, 'xylophone', p, .2, .5, .3, .5)
for k in range(8): E(23+k*.25, 'timpani', 45, .3, .25+.06*k, 0, .7)
# 4  the stamp: full hit, a silence, one last note
for i, p, v in (('timpani', 38, .95), ('tuba_stac', 38, .9), ('contrabass_pizz', 38, .9), ('bassoon', 50, .7)): E(25, i, p, .7, v, 0, .95)
[E(25, 'violins_pizz', p, .5, .85, .2, .75) for p in (62, 65, 69, 74)]
mel('bassoon_stac', [(28, 57, .5), (28.5, 53, .5), (29, 50, .6)], .45, -.1, .6); E(29, 'contrabass_pizz', 38, .8, .6, 0, .7); E(30, 'glockenspiel', 86, 1.0, .5, .2, .6)
mus = S.room(S.render(ev, dur=15, master=False), size=.28, mix=.14)[:N]
b0, b1 = int(7.05*SR), int(7.47*SR); ramp = int(.06*SR); mus[b0:b0+ramp] *= np.linspace(1, .05, ramp)[:, None]; mus[b0+ramp:b1] *= .05    # the near-silence
mus[int(12.55*SR):int(13.08*SR)] *= .25
mus = mus/np.sqrt((mus**2).mean())*.075; out = mus+fx*.55
n = int(.35*SR); out[-n:] *= np.linspace(1, 0, n)[:, None]**1.5
rms = np.sqrt((out**2).mean()); out = out/rms*.10
out = np.stack([limit(out[:, 0], .62), limit(out[:, 1], .62)], 1); os.makedirs(f'{HERE}/out', exist_ok=True); sf.write(f'{HERE}/out/mix.wav', out, SR)
db = lambda a, b: round(20*np.log10(np.sqrt((out[int(a*SR):int(b*SR)]**2).mean())+1e-9), 1)
print('level dB: shot1', db(1, 3), 'shot2', db(4, 7), 'silence', db(7.15, 7.38), 'shot3', db(7.6, 11.5), 'stamp', db(11.7, 12), 'end', db(13.5, 14.5))
sp = np.abs(np.fft.rfft(out.mean(1)))**2; f = np.fft.rfftfreq(N, 1/SR); print('energy 20-120 Hz vs rest dB', round(10*np.log10(sp[(f>20)&(f<120)].sum()/sp[f>=120].sum()), 1))
open(f'{HERE}/out/instruments.txt', 'w').write('\n'.join(map(str, S.credits(sorted({e[1] for e in ev})) if not isinstance(S.credits(['harp']), str) else [S.credits(sorted({e[1] for e in ev}))])))
