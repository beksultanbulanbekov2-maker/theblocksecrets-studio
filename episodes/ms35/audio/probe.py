import sys; sys.path.insert(0,"/home/user/musiclab")
import composer as C, numpy as np
for name,bank,prog,key in [("rain",1,122,60),("thunder",2,122,60),("thunder_lo",2,122,48),("wind",3,122,60),("howl",11,122,60),("creak",2,124,60),("door",3,124,60),("heart",4,126,60),("revcym",0,119,60),("bowedglass",0,92,60),("windchime",5,124,72),("steps",5,126,60),("scratch",4,124,60),("burst",9,125,60),("explosion",3,127,40),("cbd",8,116,36),("taiko",0,116,40)]:
    tr=C.Track("x",prog,bank=bank); tr.note(0,8.0,key,110)
    y=C.render_track(tr,12.0).mean(1)
    blk=4410; r=np.sqrt((y[:len(y)//blk*blk].reshape(-1,blk)**2).mean(1)+1e-12)
    db=20*np.log10(r)
    print(f"{name:11s} peak {20*np.log10(abs(y).max()+1e-9):6.1f} env(0.1s steps, every 5th):", " ".join(f"{v:.0f}" for v in db[::5]))
