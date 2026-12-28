"""照 beijing/design.py 的坐标连线、摆站名，写出 maps/beijing.json（由 run.py 调用）。"""
import json, math, os, re
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=os.path.join(HERE,'..','beijing.json')
from lib import layout as U; from beijing import design as D
NET=json.load(open(os.path.join(HERE,'..','..','reference','beijing','stations.json'))); SEQ={k:list(v) for k,v in NET['lines'].items()}; EN=dict(NET['en']); EN.update(getattr(D,'EN',{}))
for l,k in (('2','鼓楼大街'),('10','北土城')):                    # 环线从直段上的站起笔，接缝不落在拐角
    s=SEQ[l][:-1]; i=s.index(k); SEQ[l]=s[i:]+s[:i]+[k]
ORDER='1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 22 昌平 亦庄 房山 燕房 S1 西郊 T1 首都机场 大兴机场'.split()
LN={}
for l in ORDER:
    for k in SEQ[l]:
        if l not in LN.setdefault(k,[]): LN[k].append(l)
miss=[k for k in D.FIX if k not in LN]; assert not miss,miss
P=U.spread(ORDER,SEQ,D.FIX,skip=lambda l,a,b:l=='首都机场' and '航站楼' in a+b)      # 两座航站楼之间是单向环，另画
XY,W,Ht=U.frame(P,D.MARGIN); P={k:XY(p) for k,p in P.items()}
off=U.offsets(D.PAIRS,SEQ); HUBS=[k for k,v in LN.items() if len(v)>2]; paths={}
for l in ORDER:
    paths[l]=U.route(l,SEQ[l],P,off,lambda k:k in HUBS or '航站楼' in k or (l,k) in D.SPLIT)
    for i,(k,a,b,turn) in enumerate(paths[l]):
        if (l,k) in D.SPLIT: a,b=((P[k][0]+q[0],P[k][1]+q[1]) for q in D.SPLIT[(l,k)]); paths[l][i]=(k,a,b,turn)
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
    s=dict(name=D.WRAP.get(k,k),en=D.EN_WRAP.get(k) or wrap_en(EN.get(k,k),getattr(D,'EN_LIM',{}).get(k,19))); at=U.stops(k,[paths[l] for l in LN[k]]); x,y=P[k]
    if len(LN[k])>1:
        if k in HUBS: s.update(kind='hub',r=D.HUB_R.get(k,20.5)); 
        else:
            s['kind']='interchange'; mid,cap=U.capsule(at)
            if mid: (x,y),_=mid,s.update(cap)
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
    u=U.unit(P[r],P[k]) if r else U.unit(P[k],P[q])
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
    out=U.path_items(pts,S,lambda k:len(LN[k])>1,lambda k:D.R.get(k,30))
    if l=='首都机场':
        j=[round(v,1) for v in XY(D.JCT)]; q=[o for o in out if (o if isinstance(o,str) else o.get('s') if isinstance(o,dict) else '') in ('北新桥','东直门','三元桥')]
        q.sort(key=lambda o:['北新桥','东直门','三元桥'].index(o if isinstance(o,str) else o['s'])); out=q+[j+[0],dict(s='3号航站楼',r=24),dict(s='2号航站楼',r=24),j+[0]]
    return out
for k in ('2号航站楼','3号航站楼'): S[k]['kind']='stop'      # 单向环上没有终点站：不写明的话，排在最后的 2 号会被画成大圈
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
json.dump(dict(meta=dict(name='北京轨道交通线路图',width=W,height=Ht),theme=dict(U.THEME,walk=dict(bare=True)),terrain=terrain,lines=lines,stations=S,furniture=fu),open(OUT,'w'),ensure_ascii=False,indent=1)
print(len(S),'站，换乘',sum(len(v)>1 for v in LN.values()),W,'x',Ht,'线宽占比 %.2f%%'%(1540/W))
