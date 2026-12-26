"""Vectorised BVH reader + FK. All rotation matrices, metres, Y-up, +Z forward."""
import numpy as np
def rot(ax, d):
    a=np.radians(d); c,s=np.cos(a),np.sin(a); R=np.zeros(d.shape+(3,3)); i="XYZ".index(ax); j,k=(i+1)%3,(i+2)%3
    R[...,i,i]=1; R[...,j,j]=c; R[...,k,k]=c; R[...,j,k]=-s; R[...,k,j]=s; return R
def load(p, scale=.0254/.45):
    L=open(p).read().split("\n"); names,par,off,ch=[],[],[],[]; st=[]; i=0; cur=-1; end=False
    while not L[i].startswith("MOTION"):
        t=L[i].split(); i+=1
        if not t: continue
        if t[0] in("ROOT","JOINT"): names.append(t[1]); par.append(cur); off.append(None); ch.append([]); st.append(cur); cur=len(names)-1; end=False
        elif t[0]=="End": st.append(cur); end=True
        elif t[0]=="OFFSET":
            if not end: off[cur]=[float(x) for x in t[1:4]]
        elif t[0]=="CHANNELS": ch[cur]=t[2:]
        elif t[0]=="}": cur=st.pop() ; end=False
    dt=float(L[i+2].split()[-1]); D=np.array([[float(x) for x in l.split()] for l in L[i+3:] if l.strip()]); n=len(D)
    W=np.zeros((n,len(names),3,3)); P=np.zeros((n,len(names),3)); c=0
    for b in range(len(names)):
        R=np.broadcast_to(np.eye(3),(n,3,3)); t=np.broadcast_to(np.array(off[b]),(n,3)).copy()
        for k in ch[b]:
            v=D[:,c]; c+=1
            if k[1:]=="position":
                if par[b]<0: t[:,"XYZ".index(k[0])]=v
            else: R=R@rot(k[0],v)
        if par[b]<0: W[:,b]=R; P[:,b]=t
        else: q=par[b]; W[:,b]=W[:,q]@R; P[:,b]=P[:,q]+np.einsum("nij,nj->ni",W[:,q],t)
    rest=np.zeros((len(names),3))
    for b in range(len(names)): rest[b]=(rest[par[b]] if par[b]>=0 else 0)+np.array(off[b])
    return dict(names=names,par=par,rest=rest*scale,W=W,P=P*scale,dt=dt)
