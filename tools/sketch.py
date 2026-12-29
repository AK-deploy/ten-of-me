# turns the finished prints into the pencil sketch each customer hands over
import sys, glob, numpy as np
from PIL import Image, ImageFilter, ImageDraw
W,H=500,800
for f in glob.glob('shots/print-*.png'):
    id=f.split('print-')[1][:-4]; im=Image.open(f).convert('RGB').crop((110,176,610,976)); a=np.asarray(im,float)/255; g=a@[.3,.55,.15]; G=Image.fromarray((g*255).astype('u1'))
    inv=Image.fromarray(255-np.asarray(G)); bl=np.asarray(inv.filter(ImageFilter.GaussianBlur(7)),float)/255; line=np.clip(g/np.maximum(1-bl,.02),0,1)**2.6
    tone=.62+.38*g; k=np.clip(line*tone,0,1)[...,None]; paper=np.array([.96,.89,.74]); ink=np.array([.27,.12,.10]); col=paper*k+ink*(1-k); col=col*.72+(a*paper)*.28
    out=Image.fromarray((np.clip(col,0,1)*255).astype('u1')).convert('RGBA'); S=4; m=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(m); 
    pts=[]; r=W/2
    def bez(p0,p1,p2,p3,n=40): 
        for i in range(n+1): t=i/n; u=1-t; pts.append(tuple(2*(u**3*p0[j]+3*u*u*t*p1[j]+3*u*t*t*p2[j]+t**3*p3[j]) for j in(0,1)))
    pts.append((0,2*H)); bez((0,r*.8),(0,r*.22),(W*.24,0),(r,0)); bez((r,0),(W*.76,0),(W,r*.22),(W,r*.8)); pts.append((2*W,2*H)); d.polygon(pts,fill=255); m=m.resize((W,H),Image.LANCZOS); out.putalpha(m)
    pad=22; card=Image.new('RGBA',(W+2*pad,H+2*pad),(0,0,0,0)); dd=ImageDraw.Draw(card); dd.rounded_rectangle((0,0,W+2*pad-1,H+2*pad-1),26,fill=(246,232,198,255)); card.alpha_composite(out,(pad,pad)); 
    e=ImageDraw.Draw(card); e.line([(x/2+pad,y/2+pad) for x,y in pts],fill=(143,27,45,255),width=5); card.resize((420,652),Image.LANCZOS).save(f'game/assets/brief/{id}.webp',quality=76,method=6)
