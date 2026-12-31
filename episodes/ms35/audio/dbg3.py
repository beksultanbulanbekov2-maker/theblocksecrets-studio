import numpy as np
SR=44100; T=dict(bed=4, music=2, sfx=-4, steps=0, amb=4, vox=0, sting=-27); g=9.0
for k in ["music","sfx","amb","sting","steps","vox"]:
    x=np.load(f"_stems/{k}.npy")*10**((T[k]+g)/20)
    blk=SR//2; n=len(x)//blk; pk=20*np.log10(np.abs(x[:n*blk]).max(1).reshape(n,blk).max(1)+1e-9)
    ev=[(round(i*0.5,1), round(float(pk[i]),1)) for i in range(n) if pk[i]>-6 and (i==0 or pk[i]>=pk[i-1]) and (i==n-1 or pk[i]>=pk[i+1])]
    print(k, len(ev), ev[:60])
