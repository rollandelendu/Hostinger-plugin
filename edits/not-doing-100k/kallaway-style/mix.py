import subprocess,sys
G={'whoosh':-21,'swish':-21,'pop':-18,'cash':-18,'ding':-16,'stamp':-12,'splash':-20,'boing':-18}
EV=[(0.0,'whoosh'),(1.38,'swish'),(2.35,'pop'),(2.75,'pop'),(3.19,'pop'),(4.03,'whoosh'),(5.0,'pop'),(8.37,'stamp'),
(9.31,'swish'),(9.5,'pop'),(12.39,'cash'),(13.98,'whoosh'),(22.22,'swish',-12),(23.02,'pop',-14),
(24.13,'whoosh'),(25.1,'splash',-24),(26.45,'splash',-17),(28.61,'pop',-20),(30.39,'swish'),(31.8,'pop'),
(34.98,'whoosh',-19),(36.45,'splash',-23),(39.71,'boing'),(40.45,'splash',-22),(41.51,'pop'),(42.9,'splash',-21),(43.87,'pop'),
(44.83,'whoosh'),(45.0,'pop',-21),(47.21,'pop'),(48.93,'swish'),(49.31,'pop',-23),(49.75,'pop',-23),(50.75,'pop'),
(52.33,'whoosh'),(56.56,'pop'),(58.14,'boing'),(59.04,'pop',-20),(63.5,'whoosh',-23),
(64.39,'pop',-20),(64.72,'pop',-23),(65.05,'pop',-23),(65.38,'pop',-23),(65.71,'pop',-23),(66.04,'pop',-23),(66.19,'pop',-16),
(67.6,'swish'),(68.0,'cash'),(70.43,'whoosh',-22),(73.28,'swish'),(73.75,'swish',-23),(76.0,'cash'),(77.58,'pop',-16),
(78.6,'whoosh',-22),(79.84,'pop',-20),(81.38,'pop',-16),(82.24,'pop',-20),(83.96,'pop',-16),(84.96,'pop',-20),(88.17,'pop',-16),
(88.6,'whoosh',-22),(94.83,'swish'),(95.0,'pop',-20),(97.16,'ding'),(97.9,'pop',-18)]
IN,OUT=sys.argv[1],sys.argv[2]; RAW=len(sys.argv)>3
args=['ffmpeg','-nostdin','-v','error','-y','-i',IN,'-i','src/A.mov']
for e in EV: args+=['-i',f'sfx/{e[1]}.mp3']
fc=[]
for i,e in enumerate(EV):
    t,s=e[0],e[1]; g=e[2] if len(e)>2 else G[s]; ms=int(t*1000)
    fc.append(f"[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[e{i}]")
fc.append(''.join(f'[e{i}]' for i in range(len(EV)))+f"amix=inputs={len(EV)}:normalize=0:duration=longest[fx]")
if RAW:
    fc.append("[fx]atrim=0:100.8[a]"); args+=['-filter_complex',';'.join(fc),'-map','[a]','fx.wav']
else:
    fc.append("[1:a]aresample=48000,aformat=channel_layouts=stereo[v];[v][fx]amix=inputs=2:normalize=0:duration=first[a]")
    args+=['-filter_complex',';'.join(fc),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT]
subprocess.run(args,check=True)
