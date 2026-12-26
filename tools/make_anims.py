"""python make_anims.py <mocap_dir> <m_karim.glb> <out_dir>
Retargets motion capture to skeleton-independent world-space bone deltas (D = W_anim * W_rest^-1), 30 fps, int16 quats."""
import sys,os,json,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bvh
M,GLB,OUT=sys.argv[1:4]
B=["Hips","Spine","Spine1","Spine2","Neck","Head"]+[s+b for s in("Left","Right") for b in("Shoulder","Arm","ForeArm","Hand","UpLeg","Leg","Foot","ToeBase")]
CH=dict(Arm="ForeArm",ForeArm="Hand",UpLeg="Leg",Leg="Foot",Foot="ToeBase")
def q2m(q):
    x,y,z,w=np.moveaxis(np.asarray(q,float),-1,0); return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(np.shape(q)[:-1]+(3,3))
def m2q(m):
    t=np.stack([1+m[...,0,0]-m[...,1,1]-m[...,2,2],1-m[...,0,0]+m[...,1,1]-m[...,2,2],1-m[...,0,0]-m[...,1,1]+m[...,2,2],1+m[...,0,0]+m[...,1,1]+m[...,2,2]],-1); i=t.argmax(-1)
    a=m[...,2,1]-m[...,1,2]; b=m[...,0,2]-m[...,2,0]; c=m[...,1,0]-m[...,0,1]; d=m[...,0,1]+m[...,1,0]; e=m[...,0,2]+m[...,2,0]; f=m[...,1,2]+m[...,2,1]
    C=np.stack([np.stack([t[...,0],d,e,a],-1),np.stack([d,t[...,1],f,b],-1),np.stack([e,f,t[...,2],c],-1),np.stack([a,b,c,t[...,3]],-1)],-2)
    q=np.take_along_axis(C,i[...,None,None],-2)[...,0,:]; return q/np.linalg.norm(q,axis=-1,keepdims=True)
def arc(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b
    if c<-.9999: v=np.array([1,0,0.]); return 2*np.outer(v,v)-np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def eul(x=0,y=0,z=0): return bvh.rot("Y",np.array(float(y)))@bvh.rot("X",np.array(float(x)))@bvh.rot("Z",np.array(float(z)))
class GL:
    def __init__(s,p):
        b=open(p,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; s.j=json.loads(b[20:20+n]); s.bin=b[28+n:]; s.N=s.j["nodes"]; s.par=[-1]*len(s.N)
        for i,x in enumerate(s.N):
            for c in x.get("children",[]): s.par[c]=i
        s.id={x.get("name","").replace("mixamorig:",""):i for i,x in enumerate(s.N)}
    def acc(s,i):
        a=s.j["accessors"][i]; v=s.j["bufferViews"][a["bufferView"]]; k=dict(SCALAR=1,VEC3=3,VEC4=4)[a["type"]]
        return np.frombuffer(s.bin,np.float32,a["count"]*k,v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,k)
    def fk(s,ov={}):
        W,P,S={},{},{}
        def go(i):
            if i in W: return
            x=s.N[i]; r=ov.get((i,"rotation"),np.array(x.get("rotation",[0,0,0,1]))); t=ov.get((i,"translation"),np.array(x.get("translation",[0,0,0]))); sc=np.array(x.get("scale",[1,1,1]))
            R=q2m(r); p=s.par[i]
            if p<0: W[i],P[i],S[i]=R,t,sc
            else: go(p); W[i]=W[p]@R; P[i]=P[p]+np.einsum("...ij,...j->...i",W[p],t*S[p]); S[i]=S[p]*sc
        for i in range(len(s.N)): go(i)
        return W,P
T=GL(GLB); TW,TP=T.fk(); tp={b:TP[T.id[b]] for b in T.id if T.id[b] in TP}
def dirs(pos): return {s+a:pos[s+c]-pos[s+a] for s in("Left","Right") for a,c in CH.items()}
TD=dirs(tp); leg=lambda p:np.linalg.norm(p["LeftLeg"]-p["LeftUpLeg"])+np.linalg.norm(p["LeftFoot"]-p["LeftLeg"])
def Cs(sd):
    C={b:np.eye(3) for b in B}
    for k in TD: C[k]=arc(TD[k],sd[k])
    for s in("Left","Right"): C[s+"Hand"]=C[s+"ForeArm"]; C[s+"ToeBase"]=C[s+"Foot"]
    return C
MAP=dict(Spine="LowerBack",Spine1="Spine",Spine2="Spine1")
def cmu(k):
    a=bvh.load(f"{M}/{k}.bvh"); I={n:i for i,n in enumerate(a["names"])}; rp={n:a["rest"][i] for n,i in I.items()}; C=Cs(dirs(rp)); step=max(1,round(1/30/a["dt"]))
    D=np.stack([a["W"][::step,I[MAP.get(b,b)]]@C[b] for b in B],1); H=a["P"][::step,0]; F=np.minimum(a["P"][1:,I["LeftFoot"],1],a["P"][1:,I["RightFoot"],1])
    return D,H,leg(rp),np.percentile(F,8),step
X=GL(f"{M}/Xbot.glb"); XW,XP=X.fk()
def xbot(name):
    an=next(a for a in X.j["animations"] if a["name"]==name); ts=max(X.acc(s["input"])[-1,0] for s in an["samplers"]); n=max(2,round(ts*30)); t=np.linspace(0,ts,n,endpoint=False); ov={}
    for c in an["channels"]:
        s=an["samplers"][c["sampler"]]; p=c["target"]["path"]
        if p=="scale": continue
        ti=X.acc(s["input"])[:,0]; v=X.acc(s["output"]).astype(float)
        if p=="rotation":
            v=v.copy()
            for i in range(1,len(v)):
                if v[i]@v[i-1]<0: v[i]*=-1
        o=np.stack([np.interp(t,ti,v[:,k]) for k in range(v.shape[1])],1)
        if p=="rotation": o/=np.linalg.norm(o,axis=1,keepdims=True)
        ov[(c["target"]["node"],p)]=o
    W_,P_=X.fk(ov); rp={b:XP[X.id[b]] for b in X.id if X.id[b] in XP}; C=Cs(dirs(rp))
    bc=lambda m:np.broadcast_to(m,(n,3,3)); D=np.stack([bc(W_[X.id[b]])@XW[X.id[b]].T@C[b] for b in B],1); P=lambda b:np.broadcast_to(P_[X.id[b]],(n,3))
    return D,P("Hips").copy(),leg(rp),np.percentile(np.minimum(P("LeftFoot")[:,1],P("RightFoot")[:,1]),8),1
def yaw(D): f=D[:,0,:,2]; return np.degrees(np.arctan2(f[:,0].mean(),f[:,2].mean()))
def slerp(a,b,t):
    b=np.where((a*b).sum(-1,keepdims=True)<0,-b,b); q=a*(1-t)+b*t; return q/np.linalg.norm(q,axis=-1,keepdims=True)
clips={}; buf=[]
def add(name,src,a=None,b=None,loop=None,root="xz0",sp=1,face="mean"):
    D,H,L,ank,st=src
    if a is not None: D,H=D[a//st:b//st],H[a//st:b//st]
    if loop:
        lo,hi=[int(x*30) for x in loop]; Q=m2q(D); best=(9e9,0,0)
        for i in range(0,len(Q)-lo-6,1):
            for l in range(lo,min(hi,len(Q)-i-6)+1):
                e=(1-np.abs((Q[i:i+3]*Q[i+l:i+l+3]).sum(-1))).sum()+abs(H[i,1]-H[i+l,1])*.5
                if e<best[0]: best=(e,i,l)
        e,i,l=best; k=5; q=Q[i:i+l].copy(); w=np.linspace(0,1,k+1)[1:,None]
        drift=(H[i+l]-H[i])/l; h=H[i:i+l]-np.arange(l)[:,None]*drift; h[:,1]=H[i:i+l,1]
        for m in range(k): # crossfade the start with frames after the end
            tt=(m+.5)/k
            if i+l+m<len(Q): q[m]=slerp(Q[i+l+m],q[m],tt)
        D,H=q2m(q),h-np.array([h[:,0].mean(),0,h[:,2].mean()]); spd=np.hypot(drift[0],drift[2])*30/L; print(f"{name:10s} loop err {e:.3f} start {i} len {l} speed(leg/s) {spd:.2f}")
    else: H=H-np.array([H[0,0],0,H[0,2]]); spd=0; print(f"{name:10s} {len(D)}f")
    y=yaw(D if face=="mean" else D[:3]); R=eul(y=-y); D=R@D; H=H@R.T
    if root=="xz0": H=H*np.array([0,1,0])
    if not loop and root=="xz0" and False: pass
    q=m2q(D); h=np.stack([H[:,0]/L,(H[:,1]-ank)/L,H[:,2]/L],1)
    clips[name]=dict(o=sum(len(x) for x in buf),n=len(q),loop=bool(loop),fps=30*sp,spd=round(float(spd),3)); buf.append(np.concatenate([(q*32767).round().reshape(len(q),-1),(h*4096).round()],1).astype("<i2"))
def pose(name,hy=1.0,hz=0,**d):
    """d: bone -> direction vector (limbs) or euler deg (torso)."""
    D={b:np.eye(3) for b in B}
    for b in B:
        if b in d and b in TD: D[b]=arc(TD[b],np.array(d[b],float))
        elif b in d: D[b]=eul(*d[b])
    for s in("Left","Right"):
        if s+"Hand" not in d: D[s+"Hand"]=D[s+"ForeArm"]
        if s+"ToeBase" not in d: D[s+"ToeBase"]=D[s+"Foot"]
    for a,b in(("Hips","Spine"),("Spine","Spine1"),("Spine1","Spine2")):
        if b not in d: D[b]=D[a]
    for s in("Left","Right"):
        if s+"Shoulder" not in d: D[s+"Shoulder"]=D["Spine2"]
    q=m2q(np.stack([D[b] for b in B]))[None]; clips[name]=dict(o=sum(len(x) for x in buf),n=1,loop=True,fps=30,spd=0); buf.append(np.concatenate([(q*32767).round().reshape(1,-1),np.array([[0,hy*4096,hz*4096]])],1).astype("<i2"))
c=cmu
add("idle",xbot("idle"),loop=(3,20) if False else None); clips["idle"]["loop"]=True
add("walk",xbot("walk")); clips["walk"]["loop"]=True
add("run",xbot("run")); clips["run"]["loop"]=True
add("sprint",c("run"),8,174,loop=(.45,.8)); add("jog",c("jog"),6,149,loop=(.45,.85)); add("cwalk",c("walk"),20,999,loop=(.8,1.3))
add("idle2",c("141_20"),40,700,loop=(3,5)); add("talkA",c("18_08"),1000,1800,loop=(4,6)); add("talkB",c("19_08"),200,1950,loop=(6,11)); add("argue",c("18_10"),130,1650,loop=(4,9))
add("wave",c("141_16"),12,280); add("shrug",c("141_21"),50,250); add("shake",c("141_23"),62,150); add("phone",c("79_36"),225,360,loop=(.6,1))
add("laugh",c("13_14"),120,850,loop=(3,5)); add("sweep",c("13_23"),300,2000,loop=(3,7)); add("drink",c("13_09"),60,1050,loop=(3,7)); add("dance",c("141_12"),80,520,loop=(1,3)); add("macarena",c("143_35"),85,1190); clips["macarena"]["loop"]=True
add("sneak",c("143_41"),60,1140,loop=(.8,2)); add("carry",c("111_36"),200,1300,loop=(.8,1.4)); add("push",c("82_06"),230,980,loop=(.8,2))
add("jump",c("jump"),100,215); add("vault",c("127_25"),38,155,face="first"); add("roll",c("127_24"),40,235,face="first"); add("stepup",c("141_07"),66,225,face="first"); add("climb",c("13_33"),199,520,face="first")
add("swim",c("125_06"),1500,4300,loop=(2,6),face="mean"); add("fall",c("90_18"),72,230,root="keep",face="first"); add("getup",c("77_16"),100,470,root="keep",face="first")
add("fight",c("box"),200,2200,loop=(1.5,3)); add("punch",c("02_05"),300,440); add("kick",c("141_14"),300,430)
S=lambda **k:{("Left" if a[0]=="L" else "Right")+a[1:]:v for a,v in k.items()}
pose("drive",.12,0,Hips=(-14,0,0),Neck=(-4,0,0),Head=(0,0,0),**S(LArm=(.32,-.72,.62),RArm=(-.32,-.72,.62),LForeArm=(-.10,.28,.95),RForeArm=(.10,.28,.95),LUpLeg=(.16,.12,.98),RUpLeg=(-.12,.12,.98),LLeg=(0,-.78,.62),RLeg=(0,-.72,.69),LFoot=(0.05,-.15,.98),RFoot=(-.05,-.1,.98)))
pose("ride",.12,0,Hips=(-16,0,0),Neck=(-4,0,0),Head=(0,0,0),**S(LArm=(.28,-.9,.25),RArm=(-.28,-.9,.25),LForeArm=(-.18,-.18,.96),RForeArm=(.18,-.18,.96),LUpLeg=(.14,.05,.99),RUpLeg=(-.14,.05,.99),LLeg=(0,-.86,.5),RLeg=(0,-.86,.5),LFoot=(.08,-.3,.95),RFoot=(-.08,-.3,.95)))
pose("sit",.52,0,Hips=(-6,0,0),Neck=(2,0,0),Head=(4,0,0),**S(LArm=(.25,-.93,.25),RArm=(-.25,-.93,.25),LForeArm=(-.2,-.25,.94),RForeArm=(.2,-.25,.94),LUpLeg=(.16,-.08,.98),RUpLeg=(-.16,-.08,.98),LLeg=(0,-1,-.02),RLeg=(0,-1,.06),LFoot=(.12,-.45,.9),RFoot=(-.12,-.45,.9)))
pose("handsup",.99,0,**S(LArm=(.85,.5,.1),RArm=(-.85,.5,.1),LForeArm=(.12,.98,.1),RForeArm=(-.12,.98,.1)))
pose("cuffed",.985,0,Spine=(8,0,0),Neck=(16,0,0),Head=(22,0,0),**S(LArm=(.28,-.88,-.42),RArm=(-.28,-.88,-.42),LForeArm=(-.62,-.72,-.32),RForeArm=(.62,-.72,-.32)))
pose("lean",.94,-.12,Hips=(-9,0,0),Neck=(2,0,0),Head=(4,0,0),**S(LArm=(.35,-.9,.1),RArm=(-.35,-.9,.1),LForeArm=(-.85,.05,.5),RForeArm=(.85,-.05,.5),LUpLeg=(.05,-.97,.24),RUpLeg=(-.08,-.86,.5),LLeg=(0,-.98,.18),RLeg=(0,-.75,-.66)))
pose("opendoor",.98,0,Spine=(6,0,0),**S(RArm=(-.25,-.45,.85),RForeArm=(.05,-.1,1)))
pose("fallair",.97,0,Spine=(8,0,0),**S(LArm=(.8,-.35,.1),RArm=(-.8,-.35,.1),LForeArm=(.6,.1,.6),RForeArm=(-.6,.1,.6),LUpLeg=(.12,-.85,.45),RUpLeg=(-.12,-.95,.1),LLeg=(0,-.9,-.35),RLeg=(0,-.85,-.5)))
os.makedirs(OUT,exist_ok=True); D=np.concatenate(buf); D.tofile(OUT+"/anims.bin")
json.dump(dict(bones=B,stride=D.shape[1],clips=clips,dirs={k:[round(float(x),5) for x in v/np.linalg.norm(v)] for k,v in TD.items()}),open(OUT+"/anims.json","w")); print(D.shape,os.path.getsize(OUT+"/anims.bin"))
