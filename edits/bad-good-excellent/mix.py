import subprocess,sys
EV=[(0.0,'whoosh',-28),(0.56,'pop',-19),(2.12,'whoosh',-29),(3.12,'pop',-18),(4.72,'whoosh',-29),(6.05,'pop',-19),(7.70,'swish',-22),
(8.18,'swish',-24),(8.91,'swish',-16),(9.67,'pop',-13),
(10.5,'whoosh',-25),(10.95,'pop',-25),(11.65,'pop',-25),(12.87,'swish',-25),(16.51,'pop',-21),(20.80,'swish',-25),(25.40,'cash',-17),
(26.5,'bubbles',-24),(27.16,'buzz',-36),(27.16,'clink',-22),(28.92,'pop',-21),
(30.5,'whoosh',-18),(30.80,'pop',-21),(32.32,'swish',-25),(36.01,'pop',-21),(39.79,'swish',-25),(43.62,'pop',-21),
(46.55,'bubbles',-24),(47.37,'chime',-31),(47.37,'clink',-20),(50.33,'pop',-21),(53.89,'swish',-25),(60.88,'pop',-21),
(64.72,'whoosh',-18),(65.05,'pop',-21),(65.91,'swish',-25),(67.83,'pop',-21),(70.23,'swish',-25),
(72.0,'bubbles',-24),(72.83,'sparkle',-24),(72.83,'clink',-20),(74.58,'pop',-25),(75.0,'whoosh',-25),(76.14,'pop',-22),(93.28,'whoosh',-25),(99.66,'whoosh',-26),(99.80,'ding',-24),(80.15,'swish',-25),(84.23,'pop',-21),
(89.38,'swish',-22),(91.54,'cash',-23),(97.63,'pop',-21),(104.07,'ding',-27)]
import tmap
EV=[(tmap.M(e[0]),)+tuple(e[1:]) for e in EV]
IN,OUT=sys.argv[1],sys.argv[2]; RAW=OUT=="RAW"
args=['ffmpeg','-nostdin','-v','error','-y','-i',IN]
for e in EV: args+=['-i',f'sfx/{e[1]}.mp3']
fc=[f"[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={e[2]}dB,adelay={int(e[0]*1000)}|{int(e[0]*1000)}[e{i}]" for i,e in enumerate(EV)]
fc.append(''.join(f'[e{i}]' for i in range(len(EV)))+f"amix=inputs={len(EV)}:normalize=0:duration=longest[fx]")
if RAW:
    fc.append("[fx]atrim=0:104.13[a]"); args+=['-filter_complex',';'.join(fc),'-map','[a]','fx.wav']
else:
    fc.append("[0:a]aresample=48000,aformat=channel_layouts=stereo[v];[v][fx]amix=inputs=2:normalize=0:duration=first,volume=GAINdB,alimiter=limit=0.95[a]".replace('GAIN',sys.argv[3] if len(sys.argv)>3 else '0'))
    args+=['-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT]
subprocess.run(args,check=True)
