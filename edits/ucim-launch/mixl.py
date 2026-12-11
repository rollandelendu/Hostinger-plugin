import subprocess
D=61.0; S='sfx/'
ev=[]
for t in [0,4.2,8.2,12.2,15.6,19.6,25.6,29.0,42.0,45.6,50.4,54.6]: ev.append(('whoosh',max(t-0.12,0),-9))
for t in [1.75,4.9,9.9,10.2,10.5,10.8,22.6,46.4,48.4,57.3]+[30.2+i*1.55 for i in range(7)]: ev.append(('pop',t,-6))
for t in [17.4,27.1,41.2,43.4,44.3,55.8]: ev.append(('stamp',t,-5))
for t in [13.3,23.4,52.9]: ev.append(('swish',t,-8))
for t in [56.2,57.9]: ev.append(('ding',t,-6))
inp=['-i','music.wav']; fl=[]; lab=[]
for i,(n,t,g) in enumerate(ev):
    inp+=['-i',S+n+'.mp3']; k=i+1
    trim='atrim=0:0.15,' if n=='pop' else ''
    fl.append(f'[{k}:a]{trim}aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t*1000)}|{int(t*1000)}[e{k}]'); lab.append(f'[e{k}]')
fl.append(f"[0:a]volume='if(between(t,26.85,27.1),0.05,1)':eval=frame[mus]")
fl.append('[mus]'+''.join(lab)+f'amix=inputs={len(lab)+1}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fl),'-map','[a]','-t',str(D),'mix.wav'],check=True)
