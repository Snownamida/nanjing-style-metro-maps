"""照 lyon_design.py 的坐标连线，写出 maps/lyon.json（由 lyon.py 调用）。"""
import json, math, os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','lyon.json')
import lyon_design as D
from lyon_names import NAMES
G=json.load(open(os.path.join(HERE,'..','..','reference','lyon','osm_stops_xy.json'))); PB=json.load(open(os.path.join(HERE,'paris_base.json')))
SEQ={k:[s[0] for s in v] for k,v in G.items()}; ORDER=['A','B','C','D','T1','T2','T3','T4','T5','T6','T7','RX','F1','F2']
LN={}; 
for l in ORDER:
    for k in SEQ[l]: LN.setdefault(k,[]).append(l)
miss=[k for k in D.FIX if k not in LN]; assert not miss,miss
P={}; 
for l in ORDER:
    s=SEQ[l]; last=None; assert s[0] in D.FIX and s[-1] in D.FIX,(l,s[0],s[-1])
    for i,k in enumerate(s):
        if k in P and k not in D.FIX: 
            pass
        if k in D.FIX:
            P[k]=D.FIX[k]
            if last is not None:
                a,b=P[s[last]],P[k]; dx,dy=b[0]-a[0],b[1]-a[1]
                if min(abs(dx),abs(dy),abs(abs(dx)-abs(dy)))>.3: print('  不是横竖斜',l,s[last],'→',k,round(dx,1),round(dy,1))
                for j in range(last+1,i):
                    q=(a[0]+dx*(j-last)/(i-last),a[1]+dy*(j-last)/(i-last))
                    if s[j] in P and math.dist(P[s[j]],q)>1: print('  两线对不上',l,s[j],P[s[j]],q)
                    P[s[j]]=q
            last=i
LEFT,TOP,RIGHT,BOT=getattr(D,'MARGIN',(150,60,150,70))
x0=min(p[0] for p in P.values())-LEFT; y0=min(p[1] for p in P.values())-TOP; y0=min(y0,-318-26-34); W=int(max(p[0] for p in P.values())-x0+RIGHT); Ht=int(max(p[1] for p in P.values())-y0+BOT)
XY=lambda p:(p[0]-x0,p[1]-y0); P={k:XY(p) for k,p in P.items()}
off={}
for (a,b),sd in D.PAIRS:
    for l,o in sd.items():
        s=SEQ[l]
        if a not in s and b not in s: continue
        i=s.index(a) if a in s else None; j=s.index(b) if b in s else None
        if i is None or j is None: i=i if i is not None else len(s)-1; j=j if j is not None else len(s)-1
        for t in range(min(i,j),max(i,j)): off[(l,frozenset(s[t:t+2]))]=o
def unit(a,b):
    t=round(math.atan2(P[b][1]-P[a][1],P[b][0]-P[a][0])/(math.pi/4))*math.pi/4; return (math.cos(t),math.sin(t))
def meet(p,d1,q,d2):
    den=d1[0]*d2[1]-d1[1]*d2[0]; t=((q[0]-p[0])*d2[1]-(q[1]-p[1])*d2[0])/den; return (p[0]+t*d1[0],p[1]+t*d1[1])
paths={}
for l in ORDER:
    s=SEQ[l]; pts=[]
    for i,k in enumerate(s):
        a=off.get((l,frozenset((k,s[i-1]))),(0,0)) if i else None; b=off.get((l,frozenset((k,s[i+1]))),(0,0)) if i+1<len(s) else None
        pin=(P[k][0]+a[0],P[k][1]+a[1]) if a else None; pout=(P[k][0]+b[0],P[k][1]+b[1]) if b else None
        turn=bool(a and b) and math.dist(unit(s[i-1],k),unit(k,s[i+1]))>.02
        if turn and k not in D.HUBS: pin=pout=meet(pin,unit(s[i-1],k),pout,unit(k,s[i+1]))
        pts.append((k,pin or pout,pout or pin,turn))
    paths[l]=pts
S={}
for k,p in P.items():
    nm,en=NAMES[k]
    s=dict(name=nm,en=en); at=[q for l in LN[k] for kk,a,b,_ in paths[l] if kk==k for q in (a,b)]
    x,y=P[k]
    if len(LN[k])>1:
        if k in D.HUBS:
            s.update(kind='hub',r=getattr(D,'HUB_R',{}).get(k,20.5))
            if k in D.NODE: x,y=P[k][0]+D.NODE[k][0],P[k][1]+D.NODE[k][1]
        else:
            s['kind']='interchange'
            ds=[(a,b) for a in at for b in at]; a,b=max(ds,key=lambda z:math.dist(*z)); sp=math.dist(a,b)
            if k in getattr(D,'NODE',{}):
                ddx,ddy,w,a0=D.NODE[k]; x,y=P[k][0]+ddx,P[k][1]+ddy; s['angle']=a0
                if w: s['w']=w
            elif k=='Thiers - Lafayette':      # T1 在这里从斜转竖：胶囊横放，对准拐点
                t=next(q for l in LN[k] for kk,q,_,tn in paths[l] if kk==k and tn); xs=[q[0] for q in at]; x,y=(min(xs)+max(xs))/2,t[1]; s.update(w=44,angle=0)
            elif sp>3: x,y=(a[0]+b[0])/2,(a[1]+b[1])/2; s.update(w=round(26.4+sp,1),angle=round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])))%180)
            elif k in getattr(D,'ANGLES',{}): s['angle']=D.ANGLES[k]
    else: x,y=at[0]
    s.update(x=round(x,1),y=round(y,1))
    if k in D.RAIL: s['icons']=['rail']
    if 'Aéroport' in k: s['icons']=['airport','rail']
    if k in D.PINS: s['pin']=D.PINS[k]
    for att,src in (('name','WRAP'),('en','EN_WRAP')):
        if k in getattr(D,src,{}): s[att]=getattr(D,src)[k]
    if k in getattr(D,'ICONS',{}): s['iconAt']=D.ICONS[k]
    S[k]=s
def items(pts):
    out=[]
    for k,a,b,turn in pts:
        if k=='Thiers - Lafayette' and not turn: a,b=(a[0],S[k]['y']),(b[0],S[k]['y'])      # T4 的错位收进胶囊正中
        if math.dist(a,b)>.1: out.append([round(a[0],1),round(a[1],1),0])
        it=dict(s=k); dx,dy=round(b[0]-S[k]['x'],1),round(b[1]-S[k]['y'],1)
        if abs(dx)>.06 or abs(dy)>.06: it.update(dx=dx,dy=dy)
        if turn: it['r']=0 if k in D.HUBS or (len(LN[k])>1 and k!='Université Lyon 1') else 26
        out.append(it if len(it)>1 else k)
    return out
C={'A':'#e6007e','B':'#0d6cc0','C':'#f58220','D':'#00a94f','T1':'#0d4f9f','T2':'#6ba230','T3':'#44a3a6','T4':'#662783','T5':'#eb6736','T6':'#f191a3','T7':'#9a2758','RX':'#e33530','F1':'#7fb93c','F2':'#7fb93c'}
lines=[]
for l in ORDER:
    L=dict(id=l,name=l,color=C[l],path=items(paths[l]),textColor='#ffffff')
    if l[0]=='T' or l=='RX': L['style']='suburban'; L['legend']='快线' if l=='RX' else '电车'
    if l in D.Z: L['z']=D.Z[l]
    if l[0]=='F': L.update(legend='缆车',width=12)
    if l in getattr(D,'BADGES',{}):
        L['badges']=[]
        for b in D.BADGES[l]:
            b=dict(b)
            if 'cx' in b: k=paths[l][0 if b['at']=='start' else -1][0]; w=49 if len(l)>1 else 24.5; b.update(x=round(S[k]['x']+b.pop('cx')-w/2,1),y=round(S[k]['y']+b.pop('cy')-23,1))
            L['badges'].append(b)
    lines.append(L)
def band(line,hw):
    p=[XY(q) for q in line]; A,B=[],[]
    for i,c in enumerate(p):
        us=[((q[0]-r[0])/math.dist(q,r),(q[1]-r[1])/math.dist(q,r)) for r,q in zip(p[max(i-1,0):],p[max(i-1,0)+1:i+2])]
        n=[(-u[1],u[0]) for u in us]; b=(sum(v[0] for v in n),sum(v[1] for v in n)); L=math.hypot(*b); b=(b[0]/L,b[1]/L); m=hw/(b[0]*n[0][0]+b[1]*n[0][1])
        A.append([round(c[0]+b[0]*m,1),round(c[1]+b[1]*m,1)]); B.append([round(c[0]-b[0]*m,1),round(c[1]-b[1]*m,1)])
    return A+B[::-1]
terrain=[dict(type='water',polygons=[band(D.RHONE,26)],r=34),dict(type='water',polygons=[band(D.SAONE,26)],r=34),dict(type='water',polygons=[band(D.CANAL,15)],r=24)]
for t,x,y,v,z in getattr(D,'WATER_NAMES',[]): x,y=XY((x,y)); terrain.append(dict(type='water',rect=[0,0,0,0],label=dict(text=t,x=x,y=y,size=z,spacing=z,**({'vertical':True} if v else {}))))
if hasattr(D,'PARK'):
    cx,cy,w,h=D.PARK; cx,cy=XY((cx,cy)); q=40; a,b=w/2,h/2
    terrain.append(dict(type='green',fill='#d3ecd8',r=14,points=[[cx+i,cy+j] for i,j in ((-a+q,-b),(a-q,-b),(a,-b+q),(a,b-q),(a-q,b),(-a+q,b),(-a,b-q),(-a,-b+q))],label=dict(text='金头公园',x=cx,y=cy,size=22,spacing=8,color='#5fae7c')))
LOGO='<circle r="44" fill="#d7392b"/><path d="M-22 22V-22h10L0 0l12-22h10V22H12V-4L3 12h-6L-12-4V22z" fill="#fff"/>'
fu=dict()
if hasattr(D,'TITLE'):
    _,ty,ts=D.TITLE; ty=XY((0,ty))[1]; tx=W-62-D.LEGEND[2]*D.LEGEND[4]/2; fu['title']=dict(text='里昂轨道交通线路图',x=tx,y=ty,size=ts,spacing=ts*.107,sub='Lyon Métro & Tramway Map',subSize=ts*.62,subY=ty+ts*.84,subSpacing=2)
    fu['notes']=[dict(x=tx,y=ty+ts*.84+46+28*i,size=17,anchor='middle',text=t) for i,t in enumerate(D.NOTES)]
    x,y,w,c,sc=D.LEGEND; y=XY((0,y))[1]; x=W-62-w*sc; fu['legend']=dict(x=x,bottom=y,w=w,scale=sc,layout='row',cols=c,hubColor=C['D'],logo=LOGO,brand='里昂轨交',brandSub='MÉTRO & TRAMWAY',title='线路图',titleSub='System Map',linesTitle='线路号',keyTitle='图标',headH=117,titleSize=45,
        key=[dict(kind='stop',text='车站'),dict(kind='interchange',text='换乘站'),dict(kind='hub',text='换乘枢纽'),dict(kind='icons',icons=['airport','rail'],text='机场/火车站')])
    x,y=XY(D.COMPASS); fu['compass']=dict(x=x,y=y,size=98)
json.dump(dict(meta=dict(name='里昂轨道交通线路图',width=W,height=Ht),theme=PB['theme'],terrain=terrain,lines=lines,stations=S,furniture=fu),open(OUT,'w'),ensure_ascii=False,indent=1)
print(len(S),'站',W,'x',Ht,'线宽占比 %.2f%%'%(1540/W))
