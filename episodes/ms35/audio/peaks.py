import numpy as np, json, sys
sys.path.insert(0,'.')
SR=44100
y=np.load('_stems/premaster.npy')
cues=json.load(open('_stems/meta.json'))['cues']
blk=SR//4; n=len(y)//blk; pk=20*np.log10(np.abs(y[:n*blk]).max(1).reshape(n,blk).max(1)+1e-9)
thr=float(sys.argv[1]) if len(sys.argv)>1 else -11
ev=[i for i in range(n) if pk[i]>thr and pk[i]>=pk[max(0,i-1)] and pk[i]>=pk[min(n-1,i+1)]]
for i in ev:
    t=i*0.25; near=[c for c in cues if t-0.6<=c[0]<=t+0.3]
    print(f"{t:6.2f} {pk[i]:6.1f} | " + "; ".join(f"{c[0]:.2f} {c[2]}:{c[3][:40]}" for c in near))
