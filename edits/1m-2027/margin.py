import subprocess, numpy as np, json, sys
D = sys.argv[1]; spec = json.load(open(f'{D}/spec.json'))
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
v = rd(f'{D}/saved.mp4'); m = rd(f'{D}/raw.wav'); n = min(len(v), len(m)); v, m = v[:n], m[:n]
for a, b, db in spec.get('voice_boost', []): v[int(a*16000):int(b*16000)] *= 10**(db/20)
o = m - v; win = 4000; k = n // win
db = lambda x: 20*np.log10(np.sqrt((x[:k*win].reshape(k, win)**2).mean(1)) + 1e-9)
V, O = db(v), db(o); sp = V > np.percentile(V, 40)
print(D, 'typical margin', round(float(np.median((V-O)[sp])), 1), ' under +5:', [(round(i*.25, 2), round(float(V[i]-O[i]), 1)) for i in range(k) if sp[i] and V[i]-O[i] < 5])
