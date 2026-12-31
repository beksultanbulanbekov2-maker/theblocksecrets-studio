import numpy as np, json
SR=44100
T=dict(bed=-7.0, music=-2.5, sfx=0.0, steps=-1.0, amb=-5.0, vox=0.0, sting=4.0)
tot=None
for k in ["music","sfx","steps","amb","vox","bed","sting"]:
    x=np.load(f"_stems/{k}.npy")*10**(T[k]/20)
    blk=SR//10; n=len(x)//blk
    pk=np.abs(x[:n*blk]).max(1).reshape(n,blk).max(1)
    rms=np.sqrt((x[:n*blk]**2).mean(1).reshape(n,blk).mean(1))
    top=np.argsort(pk)[-5:][::-1]
    print(k, "peak", round(20*np.log10(pk.max()),1), "rms med", round(20*np.log10(np.median(rms)+1e-9),1), "top t:", [(round(i*0.1,1), round(20*np.log10(pk[i]),1)) for i in top])
    tot = x if tot is None else tot+x
import pyloudnorm as pyln
print("LUFS", pyln.Meter(SR).integrated_loudness(tot), "peak", 20*np.log10(np.abs(tot).max()))
blk=SR//10; n=len(tot)//blk
pk=np.abs(tot[:n*blk]).max(1).reshape(n,blk).max(1); top=np.argsort(pk)[-15:][::-1]
print([(round(i*0.1,1), round(20*np.log10(pk[i]),1)) for i in top])
# DC check
print("DC", tot.mean(0))
