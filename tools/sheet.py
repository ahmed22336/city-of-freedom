import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bvh, numpy as np
from PIL import Image, ImageDraw
M=sys.argv[1]; ids=sys.argv[3:]; N=16; S=110; im=Image.new("RGB",(N*S+90,len(ids)*S),"white"); d=ImageDraw.Draw(im)
for r,k in enumerate(ids):
    a=bvh.load(f"{M}/{k}.bvh"); n=len(a["P"]); d.text((2,r*S+4),f"{k}\n{n}f {n*a['dt']:.1f}s\nh{a['P'][:,0,1].mean():.2f}\ndy{np.ptp(a['P'][:,0,1]):.2f}\ntr{np.ptp(a['P'][:,0,[0,2]],0).round(1)}",fill="black")
    for c in range(N):
        f=int((n-1)*c/(N-1)); p=a["P"][f]; o=p[0].copy(); yaw=np.arctan2(a["W"][f,0,0,2],a["W"][f,0,2,2])-.9; co,si=np.cos(yaw),np.sin(yaw)
        x=(p[:,0]-o[0])*co-(p[:,2]-o[2])*si; X=90+c*S+S/2+x*50; Y=r*S+S-8-p[:,1]*50
        for b,q in enumerate(a["par"]):
            if q>=0: d.line((X[q],Y[q],X[b],Y[b]),fill="red" if a["names"][b].startswith("L") else "blue",width=2)
        d.text((90+c*S+2,r*S+2),str(f),fill="gray")
im.save(sys.argv[2])
