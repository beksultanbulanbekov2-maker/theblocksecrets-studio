import numpy as np, soundfile as sf, json
y,sr=sf.read('MS35_audio.wav',always_2d=True)
cues=json.load(open('_stems/meta.json'))['cues']
def r(a,b): s=y[int(a*sr):int(b*sr)]; return 20*np.log10(np.sqrt((s**2).mean())+1e-9)
def p(a,b): s=y[int(a*sr):int(b*sr)]; return 20*np.log10(np.abs(s).max()+1e-9)
d=[]
for c in cues:
  if c[2]=='STINGER':
    t=c[0]; b=r(t-1.5,t-0.1); h=r(t,t+0.6); d.append(h-b)
    print(f'{t:7.2f} sh{c[1]:3d} {c[3]:22s} before {b:6.1f}  hit-rms {h:6.1f} (+{h-b:4.1f})  hit-pk {p(t,t+0.6):6.1f}')
print('mean pop', np.mean(d))
