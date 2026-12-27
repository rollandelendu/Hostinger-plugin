import subprocess,numpy as np,json,sys
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
v=rd('text.mp4'); m=rd(sys.argv[1] if len(sys.argv)>1 else 'raw.wav'); n=min(len(v),len(m)); v,m=v[:n],m[:n]; o=m-v
win=4000; k=n//win
db=lambda x:20*np.log10(np.sqrt((x[:k*win].reshape(k,win)**2).mean(1))+1e-9)
V,O=db(v),db(o)
speech=V>np.percentile(V,40)
print('voice median (speech)',round(np.median(V[speech]),1),' music+fx median under speech',round(np.median(O[speech]),1),' typical margin',round(np.median((V-O)[speech]),1))
bad=[(round(i*0.25,2),round(V[i],1),round(V[i]-O[i],1)) for i in range(k) if speech[i] and V[i]-O[i]<5]
print('speech windows under +5 dB:',len(bad)); print(bad[:40])
