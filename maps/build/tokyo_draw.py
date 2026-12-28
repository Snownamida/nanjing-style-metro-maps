"""东京地铁图的连线：按 tokyo_design.py 的定点把每条线连起来，写出 maps/tokyo.json。"""
import json, math, os, sys
H0 = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(H0, '..', '..', 'reference', 'tokyo'); sys.path.insert(0, H0)
import tokyo_design as D; from tokyo_names import NAMES
SEQ=dict(json.load(open(REF + '/osm_stops_xy.json'))['lines']); PB=json.load(open(os.path.join(H0, 'paris_base.json')))
J=SEQ['JY'][:-1]; J=J[J.index('目白'):]+J[:J.index('目白')]; SEQ['JY']=J+J[:1]   # 接缝放在直线上的站
COL={'G':'#f39700','M':'#e60012','H':'#a4a8a8','T':'#00a7db','C':'#009944','Y':'#d7c447','Z':'#9b7cb6','N':'#00ada9','F':'#bb641d','A':'#ec6e65','I':'#006ab8','S':'#b0bf1e','E':'#b6007a','JY':'#6fbf3f'}
NM={'G':'银座线','M':'丸之内线','H':'日比谷线','T':'东西线','C':'千代田线','Y':'有乐町线','Z':'半藏门线','N':'南北线','F':'副都心线','A':'浅草线','I':'三田线','S':'新宿线','E':'大江户线','JY':'JR 山手线'}
ORDER=['G','M','H','T','C','Y','Z','N','F','A','I','S','E','JY']; DARK={'Y','S'}
P={k:list(v) for k,v in D.P.items()}; KEY=set(P); bad=[]
off={}
for (l,a,b),o in D.OFF.items():
    for q in ([l,'Mb'] if l=='M' else [l]):
        s=SEQ[q]
        if a in s and b in s:
            ia=[i for i,k in enumerate(s) if k==a]; ib=[i for i,k in enumerate(s) if k==b]; i,j=min(((x,y) for x in ia for y in ib),key=lambda z:abs(z[0]-z[1]))
            for t in range(min(i,j),max(i,j)): off[(l,s[t],s[t+1])]=o; off[(l,s[t+1],s[t])]=o
def port(l,k,o): return D.PORT.get((l,k,o),off.get((l,k,o),(0,0)))
# 两个定点之间的站匀开
for l,s in SEQ.items():
    l0='M' if l=='Mb' else l; last=None
    for i,k in enumerate(s):
        if k in KEY:
            if last is not None:
                a,b=s[last],k; pa,pb=port(l0,a,s[last+1]),port(l0,b,s[i-1]); A=(P[a][0]+pa[0],P[a][1]+pa[1]); B=(P[b][0]+pb[0],P[b][1]+pb[1])
                if any(off.get((l0,s[t],s[t+1])) for t in range(last,i)) and i-last>1 and (l0,a,s[last+1]) not in D.PORT: A,B=P[a],P[b]
                dx,dy=B[0]-A[0],B[1]-A[1]
                if min(abs(dx),abs(dy),abs(abs(dx)-abs(dy)))>1.2: bad.append(f'{l} {a}→{b} {dx:.0f},{dy:.0f}')
                for j in range(last+1,i):
                    q=[A[0]+dx*(j-last)/(i-last),A[1]+dy*(j-last)/(i-last)]
                    if s[j] in P and math.dist(P[s[j]],q)>1.5: bad.append(f'{l} {s[j]} 两线不一致')
                    P.setdefault(s[j],q)
            last=i
        elif i in(0,len(s)-1): bad.append(f'{l} 端点缺坐标 {k}')
miss=[k for s in SEQ.values() for k in s if k not in P]; assert not miss,miss
for b in bad: print('  !',b)
x0=min(p[0] for p in P.values())-D.MARGIN[0]; y0=min(p[1] for p in P.values())-D.MARGIN[1]; W=int(max(p[0] for p in P.values())-x0+D.MARGIN[2]); H=int(max(p[1] for p in P.values())-y0+D.MARGIN[3])
XY=lambda p:(p[0]-x0,p[1]-y0); P={k:XY(p) for k,p in P.items()}
def unit(a,b,l):
    pa,pb=port(l,a,b),port(l,b,a); t=round(math.atan2(P[b][1]+pb[1]-P[a][1]-pa[1],P[b][0]+pb[0]-P[a][0]-pa[0])/(math.pi/4))*math.pi/4; return (math.cos(t),math.sin(t))
def meet(p,d1,q,d2):
    den=d1[0]*d2[1]-d1[1]*d2[0]; t=((q[0]-p[0])*d2[1]-(q[1]-p[1])*d2[0])/den; return (p[0]+t*d1[0],p[1]+t*d1[1])
paths={}
for l,s in SEQ.items():
    l0='M' if l=='Mb' else l; pts=[]
    for i,k in enumerate(s):
        a=port(l0,k,s[i-1]) if i else None; b=port(l0,k,s[i+1]) if i+1<len(s) else None
        pin=(P[k][0]+a[0],P[k][1]+a[1]) if a else None; pout=(P[k][0]+b[0],P[k][1]+b[1]) if b else None
        turn=bool(a and b) and math.dist(unit(s[i-1],k,l0),unit(k,s[i+1],l0))>.02
        if turn and k not in D.HUBS and math.dist(pin,pout)>.1: pin=pout=meet(pin,unit(s[i-1],k,l0),pout,unit(k,s[i+1],l0))
        pts.append((k,pin or pout,pout or pin,turn))
    paths[l]=pts
at={}
for l in SEQ:
    for k,a,b,_ in paths[l]: at.setdefault(k,{}).setdefault('M' if l=='Mb' else l,[]).extend((a,b))
SEC={b for v in D.MERGE.values() for b in v}; TAGS=SEC|set(D.MERGE)
S={}
for k,p in P.items():
    nm,en=NAMES[k]; s=dict(name=nm,en=en); x,y=p; q=[z for v in at[k].values() for z in v]
    if len(at[k])>1 or k in D.NODE:
        if k in D.NODE and k not in SEC:
            n=D.NODE[k]; x,y=x+n[0],y+n[1]
            if len(n)==3: s.update(kind='hub',r=n[2])
            else:
                s.update(kind='interchange',angle=n[3]); 
                if n[2]: s['w']=n[2]
        elif len(at[k])>=3: s.update(kind='hub',r=20.5)
        else:
            s['kind']='interchange'; a,b=max(((a,b) for a in q for b in q),key=lambda z:math.dist(*z)); sp=math.dist(a,b)
            if sp>3: x,y=(a[0]+b[0])/2,(a[1]+b[1])/2; s.update(w=round(26.4+sp,1),angle=round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])))%180)
        if k in D.ANGLES: s['angle']=D.ANGLES[k]
    else: x,y=q[0] if math.dist(q[0],q[-1])<.1 else ((q[0][0]+q[-1][0])/2,(q[0][1]+q[-1][1])/2)
    if k in D.KIND: s['kind']=D.KIND[k]
    if k in D.PINS: s['pin']=D.PINS[k]
    if k in D.WRAP: s['name']=D.WRAP[k]
    if k in D.EN_WRAP: s['en']=D.EN_WRAP[k]
    if k in SEC: s['kind']='none'
    if k in TAGS: s['tags']=[l for l in ORDER if l in at[k]]
    if k in D.RING: s['ring']=True
    if k in D.TAG_TOP: s['tagTop']=True
    s.update(x=round(x,1),y=round(y,1)); S[k]=s
def items(l,pts):
    out=[]
    for i,(k,a,b,turn) in enumerate(pts):
        if math.dist(a,b)>.1: out.append([round(a[0],1),round(a[1],1),0])
        it=dict(s=k); dx,dy=round(b[0]-S[k]['x'],1),round(b[1]-S[k]['y'],1)
        if abs(dx)>.06 or abs(dy)>.06: it.update(dx=dx,dy=dy)
        if turn: it['r']=0 if len(at[k])>1 else 26
        out.append(it if len(it)>1 else k)
        if i+1<len(pts) and (l,k,pts[i+1][0]) in D.VIA:
            for v in D.VIA[(l,k,pts[i+1][0])]: out.append([round(c,1) for c in XY(v)])
    return out
lines=[]
for l in ORDER:
    L=dict(id=l,name=l,color=COL[l],path=items(l,paths[l]),textColor='#231815' if l in DARK else '#ffffff',legend=NM[l])
    if l=='JY': L['style']='suburban'; L['z']=-1
    if l in D.Z_ORDER: L['z']=D.Z_ORDER[l]
    if l=='M': L['branches']=[dict(path=items('Mb',paths['Mb']),badges=[])]
    if l in D.BADGES:
        L['badges']=[]
        for b in D.BADGES[l]:
            b=dict(b)
            if 'of' in b: k=b.pop('of'); w=58 if len(l)>1 else 24.5; b.update(x=round(S[k]['x']+b.pop('cx')-w/2,1),y=round(S[k]['y']+b.pop('cy')-23,1))
            L['badges'].append(b)
    lines.append(L)
def band(line,hw):
    p=[XY(q) for q in line]; A,B=[],[]
    for i,c in enumerate(p):
        us=[((q[0]-r[0])/math.dist(q,r),(q[1]-r[1])/math.dist(q,r)) for r,q in zip(p[max(i-1,0):],p[max(i-1,0)+1:i+2])]
        n=[(-u[1],u[0]) for u in us]; b=(sum(v[0] for v in n),sum(v[1] for v in n)); L=math.hypot(*b); b=(b[0]/L,b[1]/L); m=hw/(b[0]*n[0][0]+b[1]*n[0][1])
        A.append([round(c[0]+b[0]*m,1),round(c[1]+b[1]*m,1)]); B.append([round(c[0]-b[0]*m,1),round(c[1]-b[1]*m,1)])
    return A+B[::-1]
terrain=[dict(type='water',polygons=[band(ln,hw)],r=34) for ln,hw in D.RIVERS]
for poly in D.BAY: terrain.append(dict(type='water',polygons=[[[round(c,1) for c in XY(q)] for q in poly]],r=40))
for t,x,y,v,z in D.WATER_NAMES: x,y=XY((x,y)); terrain.append(dict(type='water',rect=[0,0,0,0],label=dict(text=t,x=x,y=y,size=z,spacing=z,**({'vertical':True} if v else {}))))
pt=lambda p: p and [round(c,1) for c in XY(p)]
trans=[{k:v for k,v in {'from':a,'to':b,'joint':True,'a':pt(p0),'b':pt(p1),'via':[pt(v) for v in via]}.items() if v is not None} for a,b,p0,via,p1 in D.JOINTS]
q=[XY(p) for p in D.PALACE]; terrain.append(dict(type='green',fill='#d3ecd8',r=26,points=[list(p) for p in q]))
for t,x,y,z in D.PALACE_NAMES:
    x,y=XY((x,y)); terrain.append(dict(type='green',rect=[0,0,0,0],label=dict(text=t,x=x,y=y,size=z,spacing=z*.25,color='#5fae7c')))
fu=D.furniture(XY,W,H,COL)
if __name__=='__main__': json.dump(dict(meta=dict(name='东京地铁运营线路图',width=W,height=H),theme=dict(PB['theme'],**D.THEME),terrain=terrain,lines=lines,stations=S,transfers=trans,furniture=fu),open(os.path.join(H0, '..', 'tokyo.json'), 'w'),ensure_ascii=False,indent=1)
if __name__=="__main__": print(len(S),'站',W,'x',H,'线宽占比 %.2f%%'%(1540/W))
