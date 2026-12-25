# Find clean cut points for each take: start = end of the silence before the first word,
# end = start of a REAL pause (>= 0.30 s quiet) after the last word + 0.12 s.
# A short dip between two words ("dollar | profit") is NOT the end: that bug clipped "$25 profit".
# usage: bounds.py audio16k.wav rough.txt out.txt     (rough.txt: "start end" per line, source seconds, from WhisperX)
import sys, wave
import numpy as np
w = wave.open(sys.argv[1]); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)
def db(t, d=0.025):
    x = a[int(t * 16000):int((t + d) * 16000)]; return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1) if len(x) else 0
fl = np.percentile([db(t) for t in np.arange(1, len(a) / 16000 - 1, 0.05)], 8); TH = fl + 6
out = []
for line in open(sys.argv[2]):
    if not line.strip(): continue
    s, e = map(float, line.split()[:2])
    t, q, ne = e - 0.35, 0, e
    while t < e + 1.5:
        q = q + 1 if db(t) < TH else 0
        if q * 0.01 >= 0.30: ne = max(e, t - 0.30 + 0.12); break
        t += 0.01
    t, q, ns = s + 0.1, 0, s
    while t > s - 1.0:
        q = q + 1 if db(t) < TH else 0
        if q * 0.01 >= 0.25: ns = min(s, t + 0.25 - 0.08); break
        t -= 0.01
    out.append((ns, ne)); print(f'{s:.2f}-{e:.2f} -> {ns:.2f}-{ne:.2f}')
open(sys.argv[3], 'w').write(''.join(f'{s:.3f} {e:.3f}\n' for s, e in out))
