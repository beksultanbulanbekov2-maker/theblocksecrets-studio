import sys,time; sys.path.insert(0,"/home/user/musiclab")
import composer as C, numpy as np
t=time.time()
for name,bank,prog,key in [("carstop",2,125,60),("train",6,125,60),("interf",11,127,60),("doorcreak",2,124,60),("breath",0,121,60),("choir",0,52,64),("oohs",0,53,64),("spacev",0,91,64),("musicbox",0,10,79),("warmpad",0,89,51),("mysterypad",11,96,52),("tubbell",0,14,52),("churchbell",8,14,48)]:
    tr=C.Track("x",prog,bank=bank); tr.note(0,4.0,key,110)
    y=C.render_track(tr,7.0).mean(1)
    blk=4410; r=np.sqrt((y[:len(y)//blk*blk].reshape(-1,blk)**2).mean(1)+1e-12)
    print(f"{name:11s} peak {20*np.log10(abs(y).max()+1e-9):6.1f}:", " ".join(f"{v:.0f}" for v in 20*np.log10(r)[::5]))
print(time.time()-t)
