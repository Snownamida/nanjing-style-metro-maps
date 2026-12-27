import numpy as np, cv2, json, re
P='reference/nanjing-official-2026-09.jpg'
rgb=cv2.cvtColor(cv2.imread(P),cv2.COLOR_BGR2RGB).astype(int)
H,W=rgb.shape[:2]
ref=json.load(open('refined.json')); det=json.load(open('detect.json'))
mn=rgb.min(axis=2)
navy=np.array([0x14,0x2f,0x5c])
caps=[c for c in det['caps'] if not (abs(c['iw']-c['ih'])<6 and c['iw']<32 and c['fill']<0.6)]  # drop icon holes
ORDER=['1','2','3','4','5','6','7','10','S1','S2','S3','S6','S7','S8','S9']
nodes=[]  # unified stations: dict(x,y,kind,lines:[(line,t)])
def find_node(x,y,r):
    for n in nodes:
        if (n['x']-x)**2+(n['y']-y)**2<r*r: return n
per={}
for k in ORDER:
    path=np.array(ref[k]['path']); found=[]
    T=0
    for a,b in zip(path[:-1],path[1:]):
        d=b-a; ln=np.linalg.norm(d); d=d/ln
        ts=np.arange(-12,ln+12,0.5); 
        xs=np.clip(np.round(a[0]+ts*d[0]).astype(int),0,W-1); ys=np.clip(np.round(a[1]+ts*d[1]).astype(int),0,H-1)
        w=mn[ys,xs]>236
        # runs
        i=0
        while i<len(w):
            if w[i]:
                j=i
                while j<len(w) and w[j]: j+=1
                L=(j-i)*0.5; tm=ts[(i+j-1)//2]
                if 6<=L<=60: found.append((T+tm, a[0]+tm*d[0], a[1]+tm*d[1], L))
                i=j
            else: i+=1
        T+=ln
    # dedupe (corner overlaps)
    found.sort(); ded=[]
    for f in found:
        if ded and abs(f[0]-ded[-1][0])<14 and (f[1]-ded[-1][1])**2+(f[2]-ded[-1][2])**2<200:
            if f[3]>ded[-1][3]: ded[-1]=f
        else: ded.append(f)
    per[k]=ded
    for t,x,y,L in ded:
        # snap to capsule / dot
        cap=min(caps,key=lambda c:(c['x']-x)**2+(c['y']-y)**2)
        dc=np.hypot(cap['x']-x,cap['y']-y)
        if dc<max(cap['iw'],cap['ih'])/2+6:
            n=find_node(cap['x'],cap['y'],4)
            if not n:
                n=dict(x=cap['x'],y=cap['y'],kind='interchange',cap=cap,lines=[]); nodes.append(n)
            n['lines'].append(k) if k not in n['lines'] else None; continue
        dot=min(det['dots'],key=lambda c:(c['x']-x)**2+(c['y']-y)**2)
        if np.hypot(dot['x']-x,dot['y']-y)<8: x,y,dd=dot['x'],dot['y'],dot['d']
        else:
            dd=round(L)
            if min(np.hypot(*(v-np.array([x,y]))) for v in path[1:-1])<34 if len(path)>2 else False: continue
        n=find_node(x,y,8)
        if not n:
            n=dict(x=round(float(x),1),y=round(float(y),1),kind='stop' if dd<14 else 'terminal',d=dd,lines=[]); nodes.append(n)
        n['lines'].append(k)
    print(k,len(ded),[round(f[3]) for f in ded])
json.dump(nodes,open('nodes.json','w'),indent=0,default=float)
print(len(nodes),'nodes'); 
from collections import Counter; print(Counter(n['kind'] for n in nodes))
im=cv2.imread(P)
for n in nodes:
    col={'stop':(0,0,255),'terminal':(0,160,0),'interchange':(255,0,255)}[n['kind']]
    cv2.circle(im,(int(n['x']),int(n['y'])),18,col,3)
cv2.imwrite('ov2.jpg',cv2.resize(im[750:4525,0:3200],None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA))
