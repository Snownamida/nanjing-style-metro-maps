import numpy as np, cv2, json, sys
P='reference/nanjing-official-2026-09.jpg'
im=cv2.imread(P); rgb=cv2.cvtColor(im,cv2.COLOR_BGR2RGB).astype(int)
H,W=rgb.shape[:2]
PAL={'1':'00a2e0','2':'c6003e','3':'009551','4':'7a6eb0','5':'ffea17','6':'44bcb3','7':'276c35','10':'e9c385',
     'S2':'b02c30','S3':'bb88ae','S7':'e99b97','S8':'eda560','S9':'f8bc28'}
pal={k:np.array([int(v[i:i+2],16) for i in (0,2,4)]) for k,v in PAL.items()}
def nearest(c):
    best=min(pal,key=lambda k:np.abs(pal[k]-c).sum()); return best,int(np.abs(pal[best]-c).sum())
# ---- dots
white=(rgb.min(axis=2)>238).astype(np.uint8)
n,lab,stats,cent=cv2.connectedComponentsWithStats(white,connectivity=4)
dots=[];caps=[]
navy=np.array([0x14,0x2f,0x5c])
for i in range(1,n):
    x,y,w,h,a=stats[i]
    if a<50 or a>4000 or w>90 or h>90: continue
    cx,cy=cent[i]
    r=max(w,h)/2
    # ring sample
    cols=[]
    for t in np.linspace(0,2*np.pi,24,endpoint=False):
        px=int(round(cx+(r+3.5)*np.cos(t))); py=int(round(cy+(r+3.5)*np.sin(t)))
        if 0<=px<W and 0<=py<H: cols.append(rgb[py,px])
    cols=np.array(cols)
    isnavy=(np.abs(cols-navy).sum(axis=1)<70).mean()
    if a<260 and abs(w-h)<=3 and a/(w*h)>0.68 and 8<=w<=18:
        # most common palette colour around ring
        sat=(cols.max(axis=1)-cols.min(axis=1))
        if (sat>12).mean()>=0.6 and isnavy<0.3:
            votes={}
            for c in cols:
                k,dd=nearest(c)
                if dd<60: votes[k]=votes.get(k,0)+1
            k=max(votes,key=votes.get) if votes else None
            dots.append(dict(x=round(float(cx),1),y=round(float(cy),1),d=int(max(w,h)),line=k))
            continue
    if a>=260:
        # capsule interior? check boundary pixels are navy
        mask=(lab[y:y+h,x:x+w]==i).astype(np.uint8)
        dil=cv2.dilate(np.pad(mask,4),np.ones((7,7),np.uint8))-cv2.dilate(np.pad(mask,4),np.ones((3,3),np.uint8))
        ys,xs=np.nonzero(dil); ys=ys+y-4; xs=xs+x-4
        ok=(ys>=0)&(ys<H)&(xs>=0)&(xs<W)
        cc=rgb[ys[ok],xs[ok]]
        frac=(np.abs(cc-navy).sum(axis=1)<130).mean()
        if frac>0.45:
            cnt,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
            c=max(cnt,key=cv2.contourArea)
            (rx,ry),(rw,rh),ang=cv2.minAreaRect(c)
            if rw<rh: rw,rh=rh,rw; ang+=90
            fill=a/(rw*rh+1e-6)
            caps.append(dict(x=round(rx+x,1),y=round(ry+y,1),iw=round(rw,1),ih=round(rh,1),angle=round(ang,1),fill=round(fill,2),area=int(a)))
json.dump(dict(dots=dots,caps=caps),open('detect.json','w'),indent=0)
print(len(dots),'dots',len(caps),'caps')
from collections import Counter
print(Counter(str(d['line']) for d in dots)); print(Counter(d['d'] for d in dots))
print(Counter((round(c["iw"]),round(c["ih"]),round(c["angle"])) for c in caps))
