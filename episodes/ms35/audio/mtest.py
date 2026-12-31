import sys, numpy as np, pedalboard as pb, pyloudnorm as pyln, soundfile as sf, subprocess, os
sys.path.insert(0,"/home/user/musiclab"); from mixer import true_peak_db
SR=44100; M=pyln.Meter(SR); D="/tmp/claude-0/s/085304137031/scratchpad"
import importlib.util as u
exec(open("hfpart.py").read())
y=np.load("_stems/premaster.npy"); y=pb.Pedalboard([pb.HighpassFilter(35)])(np.ascontiguousarray(y.T),SR).T; y=(pb.Pedalboard([pb.LowpassFilter(float(os.environ.get("LP","20000")))])(np.ascontiguousarray(y.T),SR).T if os.environ.get("LP") else y); y=hf_tame(y, float(os.environ.get("SPLIT","4500")), float(os.environ.get("HC","-20")))
for thr in [float(a) for a in sys.argv[1:]]:
    g=-14-M.integrated_loudness(y)
    for it in range(8):
        zz=y*10**(g/20)
        if os.environ.get("SC"):
            c=10**((thr+float(os.environ["SC"]))/20); k=0.5*c; a=np.abs(zz); zz=np.where(a>k, np.sign(zz)*(k+(c-k)*np.tanh((a-k)/(c-k))), zz).astype(np.float32)
        z=pb.Pedalboard([pb.Limiter(threshold_db=thr,release_ms=float(os.environ.get("REL","180"))),pb.Gain(thr)])(np.ascontiguousarray(zz.T),SR).T
        L=M.integrated_loudness(z); g+=-14-L
        if abs(L+14)<0.05: break
    sf.write(f"{D}/m.wav",z,SR,subtype="FLOAT")
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{D}/m.wav","-c:a","aac","-b:a","160k",f"{D}/m.m4a"],check=True)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{D}/m.m4a",f"{D}/m2.wav"],check=True)
    b,_=sf.read(f"{D}/m2.wav",always_2d=True)
    blk=SR//10; n=min(len(z),len(b))//blk
    pa=np.abs(z[:n*blk]).max(1).reshape(n,blk).max(1); pbk=np.abs(b[:n*blk]).max(1).reshape(n,blk).max(1)
    i=np.argmax(pbk)
    ov=20*np.log10(pbk+1e-9)-20*np.log10(pa+1e-9); top=[j for j in np.argsort(20*np.log10(pbk+1e-9))[-8:]]
    print("  loudest aac:", [(round(j*0.1,1), round(float(20*np.log10(pbk[j])),2), round(float(ov[j]),1)) for j in top])
    print(f"thr {thr}: L {L:.2f} TPwav {true_peak_db(z):.2f} TPaac {true_peak_db(b):.2f} worst@{i*0.1:.1f}s aac {20*np.log10(pbk[i]):.2f} wav {20*np.log10(pa[i]):.2f}", flush=True)
