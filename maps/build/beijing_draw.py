"""照 beijing_design.py 的坐标连线、摆站名，写出 maps/beijing.json（由 beijing.py 调用）。"""
import json, math, os, re
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','beijing.json')
import beijing_design as D
NET=json.load(open(os.path.join(HERE,'..','..','reference','beijing','stations.json'))); SEQ={k:list(v) for k,v in NET['lines'].items()}; EN=dict(NET['en']); EN.update(getattr(D,'EN',{}))
PB=json.load(open(HERE+'/paris_base.json'))
for l,k in (('2','鼓楼大街'),('10','北土城')):                    # 环线从直段上的站起笔，接缝不落在拐角
    s=SEQ[l][:-1]; i=s.index(k); SEQ[l]=s[i:]+s[:i]+[k]
ORDER='1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 22 昌平 亦庄 房山 燕房 S1 西郊 T1 首都机场 大兴机场'.split()
LN={}
for l in ORDER:
    for k in SEQ[l]:
        if l not in LN.setdefault(k,[]): LN[k].append(l)
miss=[k for k in D.FIX if k not in LN]; assert not miss,miss
P={}
for l in ORDER:
    s=SEQ[l]; last=None; assert s[0] in D.FIX and s[-1] in D.FIX,(l,s[0],s[-1])
    for i,k in enumerate(s):
        if k not in D.FIX: continue
        P[k]=D.FIX[k]
        if last is not None and not (l=='首都机场' and '航站楼' in s[last]+k):
            a,b=P[s[last]],P[k]; dx,dy=b[0]-a[0],b[1]-a[1]
            if min(abs(dx),abs(dy),abs(abs(dx)-abs(dy)))>.3: print('  不是横竖斜',l,s[last],'→',k,round(dx,1),round(dy,1))
            for j in range(last+1,i):
                q=(a[0]+dx*(j-last)/(i-last),a[1]+dy*(j-last)/(i-last))
                if s[j] in P and math.dist(P[s[j]],q)>1: print('  两线对不上',l,s[j],P[s[j]],q)
                P[s[j]]=q
        last=i
LEFT,TOP,RIGHT,BOT=D.MARGIN
x0=min(p[0] for p in P.values())-LEFT; y0=min(p[1] for p in P.values())-TOP; W=int(max(p[0] for p in P.values())-x0+RIGHT); Ht=int(max(p[1] for p in P.values())-y0+BOT)
XY=lambda p:(p[0]-x0,p[1]-y0); P={k:XY(p) for k,p in P.items()}
off={}
for (a,b),sd in D.PAIRS:
    for l,o in sd.items():
        s=SEQ[l]; i,j=s.index(a),s.index(b)
        for t in range(min(i,j),max(i,j)): off[(l,frozenset(s[t:t+2]))]=o
def unit(a,b):
    t=round(math.atan2(P[b][1]-P[a][1],P[b][0]-P[a][0])/(math.pi/4))*math.pi/4; return (math.cos(t),math.sin(t))
def meet(p,d1,q,d2):
    den=d1[0]*d2[1]-d1[1]*d2[0]; t=((q[0]-p[0])*d2[1]-(q[1]-p[1])*d2[0])/den; return (p[0]+t*d1[0],p[1]+t*d1[1])
HUBS=[k for k,v in LN.items() if len(v)>2]
paths={}
for l in ORDER:
    s=SEQ[l]; pts=[]
    for i,k in enumerate(s):
        a=off.get((l,frozenset((k,s[i-1]))),(0,0)) if i else None; b=off.get((l,frozenset((k,s[i+1]))),(0,0)) if i+1<len(s) else None
        pin=(P[k][0]+a[0],P[k][1]+a[1]) if a is not None else None; pout=(P[k][0]+b[0],P[k][1]+b[1]) if b is not None else None
        turn=pin is not None and pout is not None and math.dist(unit(s[i-1],k),unit(k,s[i+1]))>.02
        if turn and k not in HUBS and '航站楼' not in k: pin=pout=meet(pin,unit(s[i-1],k),pout,unit(k,s[i+1]))
        if (l,k) in D.SPLIT: (ax,ay),(bx,by)=D.SPLIT[(l,k)]; pin,pout=(P[k][0]+ax,P[k][1]+ay),(P[k][0]+bx,P[k][1]+by)
        pts.append((k,pin or pout,pout or pin,turn))
    paths[l]=pts
# ── 站名 ──
def wrap_en(t,lim):
    t=t.replace('’',"'")
    if '\n' in t or len(t)<=lim: return t
    w=t.split(' '); best=None
    for i in range(1,len(w)):
        a,b=' '.join(w[:i]),' '.join(w[i:]); m=max(len(a),len(b))
        if best is None or m<best[0]: best=(m,a+'\n'+b)
    return best[1] if best else t
T_START=lambda c:c in('R','UR','DR','ur','dr')
def pin(k,code,single,hub):
    name=S[k]['name']; n=name.count('\n')+1; m=S[k]['en'].count('\n')+1; h=23*n+10*m; c=code.rstrip('0123456789+-.,'); ex=code[len(c):]
    ox,oy=0,0
    if (k in D.RAIL or k in D.AIR) and T_START(c): ox+=42       # 图标在站名左边，字往右让
    if ex: a,b=(float(v) for v in ex.strip(',').split(',')); ox+=a; oy+=b
    g=0 if single else (13 if not hub else 11)          # 换乘站符号横向伸出更多
    T={'R':(15+g,-h/2-1,'start'),'L':(-15-g,-h/2-1,'end'),'U':(0,-h-(14 if single else 16 if not hub else 25),'middle'),'D':(0,13 if single else 15 if not hub else 24,'middle'),
       'UR':(13,-h-15,'start'),'UL':(-13,-h-15,'end'),'DR':(13,13,'start'),'DL':(-13,13,'end'),                       # 横竖交叉：四个象限
       'ur':(12,-h-1,'start'),'dl':(-12,2,'end'),'dr':(12,2,'start'),'ul':(-12,-h+1,'end')}[c]                        # 斜线：空的那一侧
    if hub and c in('UR','UL','DR','DL'): T=(T[0]+(5 if T[0]>0 else -5),T[1]+(-3 if T[1]<0 else 3),T[2])
    return dict(dx=round(T[0]+ox,1),dy=round(T[1]+oy,1),anchor=T[2],wrap=False,**({'sx':D.SX[k]} if k in D.SX else {}))
S={}
for k,p in P.items():
    s=dict(name=D.WRAP.get(k,k),en=D.EN_WRAP.get(k) or wrap_en(EN.get(k,k),getattr(D,'EN_LIM',{}).get(k,19))); at=[q for l in LN[k] for kk,a,b,_ in paths[l] if kk==k for q in (a,b)]; x,y=P[k]
    if len(LN[k])>1:
        if k in HUBS: s.update(kind='hub',r=D.HUB_R.get(k,20.5)); 
        else:
            s['kind']='interchange'; a,b=max(((a,b) for a in at for b in at),key=lambda z:math.dist(*z)); sp=math.dist(a,b)
            if sp>3: x,y=(a[0]+b[0])/2,(a[1]+b[1])/2; s.update(w=round(26.4+sp,1),angle=round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])))%180)
            if k in D.ANGLES: s['angle']=D.ANGLES[k]
        if k in D.W: s['w']=D.W[k]
        if k in D.NODE: x+=D.NODE[k][0]; y+=D.NODE[k][1]
    else: x,y=at[0]
    s.update(x=round(x,1),y=round(y,1)); S[k]=s
    if k in D.RAIL: s['icons']=['rail']
    if k in D.AIR: s['icons']=['airport']
    if k in D.OUT: s['icons']=['walk']; s['iconAt']=dict(dx=D.OUT[k][0],dy=D.OUT[k][1])
    if k in D.ICONS: s['iconAt']=dict(dx=D.ICONS[k][0],dy=D.ICONS[k][1])
def auto(l,i):
    s=SEQ[l]; k=s[i]; q=s[i+1] if i+1<len(s) else None; r=s[i-1] if i else None
    u=unit(r,k) if r else unit(k,q)
    if abs(u[1])<.1: return 'h'
    if abs(u[0])<.1: return 'R'
    return 'ur' if u[0]*u[1]>0 else 'dr'
for l in ORDER:
    up=False
    for i,k in enumerate(SEQ[l]):
        if 'pin' in S[k]: continue
        single=len(LN[k])==1; c=D.SIDE.get(k)
        if c is None:
            c=auto(l,i) if single else 'UR'
            if c=='h': c='U' if up else 'D'; up=not up
        elif single: up=not c.startswith('U')
        S[k]['pin']=pin(k,c,single,k in HUBS)
def items(l,pts):
    out=[]
    for k,a,b,turn in pts:
        if math.dist(a,b)>.1: out.append([round(a[0],1),round(a[1],1),0])
        it=dict(s=k); dx,dy=round(b[0]-S[k]['x'],1),round(b[1]-S[k]['y'],1)
        if abs(dx)>.06 or abs(dy)>.06: it.update(dx=dx,dy=dy)
        if turn: it['r']=0 if len(LN[k])>1 else D.R.get(k,30)
        out.append(it if len(it)>1 else k)
    if l=='首都机场':
        j=[round(v,1) for v in XY(D.JCT)]; q=[o for o in out if (o if isinstance(o,str) else o.get('s') if isinstance(o,dict) else '') in ('北新桥','东直门','三元桥')]
        q.sort(key=lambda o:['北新桥','东直门','三元桥'].index(o if isinstance(o,str) else o['s'])); out=q+[j+[0],dict(s='3号航站楼',r=24),dict(s='2号航站楼',r=24),j+[0]]
    return out
C={'1':'#c13730','2':'#136097','3':'#e60033','4':'#008e9c','5':'#a61c80','6':'#d29708','7':'#fac671','8':'#009b6b','9':'#8ec31f','10':'#009bc0','11':'#ed796a','12':'#c66b00','13':'#f6e611','14':'#d5a7a1','15':'#69347d','16':'#76a22d','17':'#00a9a9','18':'#5654a2','19':'#d6abc1','22':'#f7c7cd','房山':'#e36021','昌平':'#dd82b3','亦庄':'#e40077','燕房':'#e36021','S1':'#b25a21','西郊':'#e6061a','T1':'#e6061a','首都机场':'#a39bbb','大兴机场':'#034ba0'}
DARK={'7','9','13','14','19','22'}; SUB={'昌平','亦庄','房山','燕房','S1','西郊','T1','首都机场','大兴机场'}
lines=[]
for l in ORDER:
    L=dict(id=l,name=l,color=C[l],path=items(l,paths[l]),textColor='#231815' if l in DARK else '#ffffff',badges=[])
    if l in SUB: L.update(style='suburban',legend='线',legendOwn=True)
    if l in D.BREAK: L['legendBreak']=True
    if l in D.Z: L['z']=D.Z[l]
    for b in D.BADGES.get(l,[]):
        wide=not re.match(r'^[A-Z0-9]+$',l)
        if isinstance(b[0],str): q=(S[b[0]]['x']+b[1],S[b[0]]['y']+b[2]); d={}
        else: q=XY(b); d=dict(halo=True)
        L['badges'].append(dict(x=round(q[0],1),y=round(q[1],1),center=True,**d,**({'h':34} if wide else {})))
    lines.append(L)
fu,terrain=D.scene(XY,W,Ht,S,lines)
json.dump(dict(meta=dict(name='北京轨道交通线路图',width=W,height=Ht),theme=PB['theme'],terrain=terrain,lines=lines,stations=S,furniture=fu),open(OUT,'w'),ensure_ascii=False,indent=1)
print(len(S),'站，换乘',sum(len(v)>1 for v in LN.values()),W,'x',Ht,'线宽占比 %.2f%%'%(1540/W))
