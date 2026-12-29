# Sculpts the dolls as distance fields (smooth joins, like clay), meshes them and packs them for the game.
import numpy as np, json, sys
from skimage.measure import marching_cubes
import fast_simplification as fs
V=lambda *a: np.array(a,float)
def length(p): return np.sqrt((p*p).sum(-1))
def sphere(c,r): return lambda p: length(p-V(*c))-r
def ell(c,r):
    r=V(*r); c=V(*c)
    def f(p): q=(p-c); k0=length(q/r); k1=length(q/(r*r)); return k0*(k0-1)/np.maximum(k1,1e-6)
    return f
def cap(a,b,r0,r1=None):
    a=V(*a); b=V(*b); r1=r0 if r1 is None else r1; d=b-a; L=(d*d).sum()
    def f(p): h=np.clip(((p-a)@d)/L,0,1); return length(p-a-h[...,None]*d)-(r0+(r1-r0)*h)
    return f
def chain(pts,rs,k=.03): 
    rs=rs if hasattr(rs,'__len__') else [rs]*len(pts)
    return U(*[cap(pts[i],pts[i+1],rs[i],rs[i+1]) for i in range(len(pts)-1)],k=k)
def torus(c,R,r,ax=1,tilt=(0,0),squash=1):
    c=V(*c); 
    def f(p):
        q=p-c; q=rot(q,tilt); a=q[...,ax]; o=[i for i in range(3) if i!=ax]; m=np.sqrt(q[...,o[0]]**2+(q[...,o[1]]*squash)**2)-R; return np.sqrt(m*m+a*a)-r
    return f
def rot(q,t):
    x,y,z=q[...,0],q[...,1],q[...,2]; c,s=np.cos(t[0]),np.sin(t[0]); y,z=c*y-s*z,s*y+c*z; c,s=np.cos(t[1]),np.sin(t[1]); x,y=c*x-s*y,s*x+c*y; return np.stack([x,y,z],-1)
def box(c,b,r=.02):
    c=V(*c); b=V(*b)-r
    def f(p): q=np.abs(p-c)-b; return length(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
    return f
def cyl(c,R,h,ax=1,r=.01):
    c=V(*c); o=[i for i in range(3) if i!=ax]
    def f(p): q=p-c; d=np.stack([np.sqrt(q[...,o[0]]**2+q[...,o[1]]**2)-R+r,np.abs(q[...,ax])-h+r],-1); return length(np.maximum(d,0))+np.minimum(d.max(-1),0)-r
    return f
def cone(c,r0,r1,h,k=.01): # y axis, base at c
    return cap(c,(c[0],c[1]+h,c[2]),r0,r1)
def lathe(prof,mod=None,sm=True):
    P=np.array(prof,float)
    if sm:
        from scipy.interpolate import CubicSpline
        t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; cs=CubicSpline(t,P); P=cs(np.linspace(0,t[-1],80)); P[:,0]=np.maximum(P[:,0],0)
    A,B=P[:-1],P[1:]
    def f(p):
        rr=np.sqrt(p[...,0]**2+p[...,2]**2); 
        if mod is not None: rr=rr/mod(np.arctan2(p[...,0],p[...,2]),p[...,1])
        q=np.stack([rr,p[...,1]],-1); best=np.full(rr.shape,1e9); ins=np.zeros(rr.shape,bool)
        for a,b in zip(A,B):
            d=b-a; h=np.clip(((q-a)@d)/max(d@d,1e-9),0,1); best=np.minimum(best,length(q-a-h[...,None]*d))
            c=((a[1]>q[...,1])!=(b[1]>q[...,1])); xi=a[0]+(q[...,1]-a[1])*(d[0])/(d[1] if abs(d[1])>1e-9 else 1e-9); ins^=c&(rr<xi)
        return np.where(ins,-best,best)
    return f
def U(*fs_,k=0):
    def f(p):
        d=fs_[0](p)
        for g in fs_[1:]:
            e=g(p)
            if k: h=np.clip(.5+.5*(e-d)/k,0,1); d=e+(d-e)*h-k*h*(1-h)
            else: d=np.minimum(d,e)
        return d
    return f
def sub(a,b,k=.02): 
    def f(p): d,e=a(p),-b(p); h=np.clip(.5-.5*(d-e)/k,0,1); return d+(e-d)*h+k*h*(1-h)
    return f
def inter(a,b): return lambda p: np.maximum(a(p),b(p))
def off(a,r): return lambda p: a(p)-r
def tr(a,t,rx=0,rz=0,ry=0,s=1): 
    t=V(*t)
    def f(p):
        q=(p-t)/s; c,n=np.cos(ry),np.sin(ry); q=np.stack([c*q[...,0]-n*q[...,2],q[...,1],n*q[...,0]+c*q[...,2]],-1); return a(rot(q,(rx,rz)))*s
    return f
def mirror(a): return lambda p: a(np.concatenate([np.abs(p[...,:1]),p[...,1:]],-1))
def half(ax,at,sgn=1): return lambda p: sgn*(p[...,ax]-at)
def shell(a,t): return lambda p: np.abs(a(p))-t

import os
OUT=[]; OUTL=[]
def part(doll,name,f,lo,hi,mat,cell=.02,tris=3000,pivot=(0,0,0),uv='flat'):
    lo,hi=V(*lo),V(*hi); n=np.ceil((hi-lo)/cell).astype(int)+1; ax=[lo[i]+np.arange(n[i])*cell for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
    D=np.stack([f(G[i:i+1])[0] for i in range(n[0])]); 
    if D.min()>0: raise SystemExit(f'{doll}.{name}: nothing there')
    v,t,_,_=marching_cubes(D,0,spacing=(cell,)*3); v=v+lo; t=t[:,::-1]
    for L,want in ((OUT,tris),(OUTL,max(120,int(tris*.24)))):
        q,w=v,t
        if len(w)>want: q,w=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_reduction=1-want/len(t))
        q=np.asarray(q,float); w=np.asarray(w); e=cell*.6; N=np.stack([f(q+V(*d))-f(q-V(*d)) for d in ((e,0,0),(0,e,0),(0,0,e))],-1); N/=np.maximum(length(N)[:,None],1e-9)
        fn=np.cross(q[w[:,1]]-q[w[:,0]],q[w[:,2]]-q[w[:,0]])
        if (fn*N[w[:,0]]).sum()<0: w=w[:,::-1]
        L.append(dict(doll=doll,name=name,mat=mat,uv=uv,pivot=list(pivot),v=q-V(*pivot),n=N,t=w))
def save(path): save1(path,OUT); save1(path.replace('c_','l_'),OUTL)
def save1(path,OUT):
    B=bytearray(); M=[]
    for o in OUT:
        lo=o['v'].min(0); hi=o['v'].max(0); q=np.round((o['v']-lo)/np.maximum(hi-lo,1e-9)*65535).astype('<u2'); nn=np.round(o['n']*127).astype('i1'); t=o['t'].astype('<u2'); assert len(q)<65536
        m={k:o[k] for k in('doll','name','mat','uv','pivot')}; m.update(at=o.get("at") and None); m.pop("at"); m.update(off=o.get("at",[0,0,0]),lo=[round(float(x),5) for x in lo],size=[round(float(x),5) for x in hi-lo],nv=len(q),nt=len(t),at=len(B)); B+=q.tobytes(); B+=nn.tobytes(); B+=b'\0'*(-len(B)%4); m['ti']=len(B); B+=t.tobytes(); B+=b'\0'*(-len(B)%4); M.append(m)
    open(path+'.bin','wb').write(B); json.dump(M,open(path+'.json','w'),separators=(',',':')); print(path,len(B)/1e6,'MB',len(M),'parts',sum(m['nt'] for m in M),'tris')
