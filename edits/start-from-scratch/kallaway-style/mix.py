import subprocess
G={'whoosh':-21,'pop':-15,'tick':-20,'cash':-17,'ding':-17,'swish':-21}
EV=[(0.0,'whoosh'),(0.78,'pop'),(3.10,'cash'),(8.45,'swish'),(8.48,'pop'),(11.09,'tick'),(12.51,'pop'),(13.87,'tick'),
(16.50,'whoosh'),(19.95,'pop'),(20.39,'swish'),(25.05,'pop'),(25.61,'tick'),(28.20,'whoosh'),(29.48,'swish'),(30.44,'pop'),
(33.66,'swish'),(34.90,'tick'),(38.16,'tick'),(39.54,'pop'),(42.08,'tick'),(43.84,'pop'),(45.22,'tick'),(47.66,'pop'),
(54.05,'swish'),(55.03,'tick'),(55.81,'ding')]
args=['ffmpeg','-nostdin','-v','error','-y','-i','video.mp4']
for _,s in EV: args+=['-i',f'sfx/{s}.mp3']
fc=[]
for i,(t,s) in enumerate(EV):
    fc.append(f"[{i+1}:a]aresample=44100,aformat=channel_layouts=stereo,volume={G[s]}dB,adelay={int(t*1000)}|{int(t*1000)}[e{i}]")
fc.append(''.join(f'[e{i}]' for i in range(len(EV)))+f"amix=inputs={len(EV)}:normalize=0:duration=longest[fx]")
fc.append("[0:a]aformat=channel_layouts=stereo[v];[v][fx]amix=inputs=2:normalize=0:duration=first[a]")
args+=['-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','final.mp4']
subprocess.run(args,check=True)
# fx-only for margin check
args2=args[:]; args2[-12:]=[]  # unused
