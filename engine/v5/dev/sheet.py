import sys, os
from PIL import Image, ImageDraw
d=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 6
fs=sorted(f for f in os.listdir(d) if f.endswith('.png'))
if len(sys.argv)>4: fs=[f for f in fs if int(f[1:5]) in set(int(x) for x in sys.argv[4].split(','))]
im0=Image.open(os.path.join(d,fs[0])); w,h=im0.size
sc=min(1.0, 300/w); W,H=int(w*sc),int(h*sc)
rows=(len(fs)+cols-1)//cols; S=Image.new('RGB',(W*cols,(H+18)*rows),(20,20,20)); dr=ImageDraw.Draw(S)
for i,f in enumerate(fs):
    x=(i%cols)*W; y=(i//cols)*(H+18)
    S.paste(Image.open(os.path.join(d,f)).convert('RGB').resize((W,H)),(x,y+18)); dr.text((x+4,y+3),f,fill=(255,255,0))
S.save(out,quality=88)
