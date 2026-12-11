import subprocess, json, sys
F={float(k):v for k,v in json.load(open('fwd.json')).items()}
D=81.5; S='sfx/'; ev=[]
for t in [0,4.2,8.2,12.2,15.6,19.6,25.6,29.0,42.0,45.6,50.4,54.6]: ev.append(('whoosh',max(F[t]-0.12,0),-15))
for t in [1.75,4.9,9.9,10.2,10.5,10.8,22.6,46.4,48.4,57.3]+[round(30.2+i*1.55,2) for i in range(7)]: ev.append(('pop',F[t],-13))
for t in [17.4,27.1,41.2,43.4,44.3,55.8]: ev.append(('stamp',F[t],-12))
for t in [13.3,23.4,52.9]: ev.append(('swish',F[t],-15))
for t in [56.2,57.9]: ev.append(('ding',F[t],-24))
inp=['-i','music_vo.wav','-i','vo/vo.mp3']; fl=[]; lab=[]
for i,(n,t,g) in enumerate(ev):
    inp+=['-i',S+n+'.mp3']; k=i+2
    trim='atrim=0:0.15,' if n=='pop' else ''
    fl.append(f'[{k}:a]{trim}aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={int(t*1000)}|{int(t*1000)}[e{k}]'); lab.append(f'[e{k}]')
fl.append('[1:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=81.5,asplit=3[v][vsc][vout]')
fl.append('[0:a]volume=-14dB[m0];[m0][vsc]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=350[mus]')
fl.append('[mus]'+''.join(lab)+f'amix=inputs={len(lab)+1}:normalize=0:duration=first[bed]')
fl.append('[bed]asplit=2[bed1][bedout]')
fl.append('[v][bed1]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]')
subprocess.run(['ffmpeg','-y','-loglevel','error']+inp+['-filter_complex',';'.join(fl),'-map','[a]','-t',str(D),'mix_vo.wav','-map','[vout]','-t',str(D),'raw_voice.wav','-map','[bedout]','-t',str(D),'raw_bed.wav'],check=True)
