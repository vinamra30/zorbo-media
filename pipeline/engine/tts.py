import sys, soundfile as sf, numpy as np, json
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/pipe/models/kokoro-v1.0.onnx','/home/claude/pipe/models/voices-v1.0.bin')
voice=sys.argv[2] if len(sys.argv)>2 else 'bm_george'
lines=[l.strip() for l in open(sys.argv[1]) if l.strip()]
out=[];t=0;meta=[];sr=24000
GAP=float(sys.argv[4]) if len(sys.argv)>4 else 0.28
gap=np.zeros(int(GAP*sr),dtype=np.float32)
import hashlib,os
os.makedirs('.ttscache',exist_ok=True)
for l in lines:
    h='.ttscache/'+hashlib.md5((voice+str(sys.argv[3:])+l).encode()).hexdigest()+'.npy'
    if os.path.exists(h): a=np.load(h); sr=24000
    else:
        a,sr=k.create(l,voice=voice,speed=float(sys.argv[3]) if len(sys.argv)>3 else 0.95,lang='en-gb'); np.save(h,a)
    meta.append({'text':l,'start':t,'end':t+len(a)/sr}); out+= [a,gap]; t+=len(a)/sr+GAP
sf.write('voice.wav',np.concatenate(out),sr); json.dump(meta,open('timing.json','w'),indent=1)
print(round(t,2))
