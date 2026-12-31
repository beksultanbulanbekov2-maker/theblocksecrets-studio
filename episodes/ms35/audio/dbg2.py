import numpy as np, sys, json, pyloudnorm as pyln
SR=44100; M=pyln.Meter(SR)
S={k:np.load(f"_stems/{k}.npy") for k in ["music","sfx","steps","amb","vox","bed","sting"]}
def test(T):
    tot=sum(S[k]*10**(T[k]/20) for k in S)
    L=M.integrated_loudness(tot); g=-14-L
    out={"g":round(g,1)}
    for k in S:
        x=S[k]*10**((T[k]+g)/20)
        out[k]=round(20*np.log10(np.abs(x).max()+1e-9),1)
    # short-term 3s percentiles of total after gain
    y=tot*10**(g/20); st=[]
    for i in range(0,len(y)-3*SR,SR): st.append(M.integrated_loudness(y[i:i+3*SR]) if np.abs(y[i:i+3*SR]).max()>1e-4 else -70)
    st=np.array(st); out["st p10/50/95/max"]=[round(float(np.percentile(st,p)),1) for p in (10,50,95)]+[round(float(st.max()),1)]
    print(T, out, flush=True)
for T in [dict(bed=0, music=0, sfx=0, steps=0, amb=0, vox=0, sting=-30),
          dict(bed=4, music=2, sfx=-4, steps=0, amb=4, vox=0, sting=-30),
          dict(bed=4, music=2, sfx=-6, steps=-2, amb=4, vox=-2, sting=-27)]:
    test(T)
