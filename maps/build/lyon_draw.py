"""照 lyon_design.py 的坐标连线，写出 maps/lyon.json（由 lyon.py 调用）。"""
import json, math, os
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','lyon.json')
import layout as U, lyon_design as D
from lyon_names import NAMES
G=json.load(open(os.path.join(HERE,'..','..','reference','lyon','osm_stops_xy.json')))
SEQ={k:[s[0] for s in v] for k,v in G.items()}; ORDER=['A','B','C','D','T1','T2','T3','T4','T5','T6','T7','RX','F1','F2']
LN={}; 
for l in ORDER:
    for k in SEQ[l]: LN.setdefault(k,[]).append(l)
miss=[k for k in D.FIX if k not in LN]; assert not miss,miss
P=U.spread(ORDER,SEQ,D.FIX)
XY,W,Ht=U.frame(P,getattr(D,'MARGIN',(150,60,150,70)),top=-318-26-34); P={k:XY(p) for k,p in P.items()}
off=U.offsets(D.PAIRS,SEQ); paths={l:U.route(l,SEQ[l],P,off,lambda k:k in D.HUBS) for l in ORDER}
S={}
for k,p in P.items():
    nm,en=NAMES[k]
    s=dict(name=nm,en=en); at=U.stops(k,[paths[l] for l in LN[k]])
    x,y=P[k]
    if len(LN[k])>1:
        if k in D.HUBS:
            s.update(kind='hub',r=getattr(D,'HUB_R',{}).get(k,20.5))
            if k in D.NODE: x,y=P[k][0]+D.NODE[k][0],P[k][1]+D.NODE[k][1]
        else:
            s['kind']='interchange'
            mid,cap=U.capsule(at)
            if k in getattr(D,'NODE',{}):
                ddx,ddy,w,a0=D.NODE[k]; x,y=P[k][0]+ddx,P[k][1]+ddy; s['angle']=a0
                if w: s['w']=w
            elif k=='Thiers - Lafayette':      # T1 在这里从斜转竖：胶囊横放，对准拐点
                t=next(q for l in LN[k] for kk,q,_,tn in paths[l] if kk==k and tn); xs=[q[0] for q in at]; x,y=(min(xs)+max(xs))/2,t[1]; s.update(w=26.4+2*D.H,angle=0)
            elif mid: (x,y),_=mid,s.update(cap)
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
    pts=[(k,(a[0],S[k]['y']),(b[0],S[k]['y']),t) if k=='Thiers - Lafayette' and not t else (k,a,b,t) for k,a,b,t in pts]      # T4 的错位收进胶囊正中
    return U.path_items(pts,S,lambda k:k in D.HUBS or (len(LN[k])>1 and k!='Université Lyon 1'))
C={'A':'#e6007e','B':'#0d6cc0','C':'#f58220','D':'#00a94f','T1':'#0d4f9f','T2':'#6ba230','T3':'#44a3a6','T4':'#662783','T5':'#eb6736','T6':'#f191a3','T7':'#9a2758','RX':'#e33530','F1':'#7fb93c','F2':'#7fb93c'}
lines=[]
for l in ORDER:
    L=dict(id=l,name=l,color=C[l],path=items(paths[l]),textColor='#ffffff')
    if l[0]=='T': L.update(legend='电车',width=D.WT)                  # 电车画细实线，和巴黎全图一致
    if l=='RX': L.update(legend='快线',style='suburban')
    if l in D.Z: L['z']=D.Z[l]
    if l[0]=='F': L.update(legend='缆车',width=12,style='suburban')                  # 缆车是齿轨起家的，画细条纹
    if l in getattr(D,'BADGES',{}):
        L['badges']=[]
        for b in D.BADGES[l]:
            b=dict(b)
            if 'cx' in b: k=paths[l][0 if b['at']=='start' else -1][0]; w=49 if len(l)>1 else 24.5; b.update(x=round(S[k]['x']+b.pop('cx')-w/2,1),y=round(S[k]['y']+b.pop('cy')-23,1))
            L['badges'].append(b)
    lines.append(L)
band=lambda line,hw:U.band([XY(q) for q in line],hw)
terrain=[dict(type='water',polygons=[band(D.RHONE,26)],r=34),dict(type='water',polygons=[band(D.SAONE,26)],r=34),dict(type='water',polygons=[band(D.CANAL,15)],r=24)]
for t,x,y,v,z in getattr(D,'WATER_NAMES',[]): terrain.append(U.water_name(t,XY((x,y)),z,z,v))
if hasattr(D,'PARK'):
    pts,cx,cy,z=D.PARK; terrain.append(dict(type='green',fill='#d3ecd8',r=22,points=[list(q) for q in pts],label=dict(text='金头公园',x=cx,y=cy,size=z,spacing=16,color='#5fae7c')))
# 标志：里昂的城徽是狮子（城名 Lyon 也和 lion 同形）。鬃毛画成花瓣，对应南京标志的梅花；脸就是一个 M，取意 TCL 地铁的 M。自己画的，不是官方标志
LOGO='<path d="M14.4 -39.5A17.5 17.5 0 0 1 36.4 -21.0A17.5 17.5 0 0 1 41.4 7.3A17.5 17.5 0 0 1 27.0 32.2A17.5 17.5 0 0 1 0.0 42.0A17.5 17.5 0 0 1 -27.0 32.2A17.5 17.5 0 0 1 -41.4 7.3A17.5 17.5 0 0 1 -36.4 -21.0A17.5 17.5 0 0 1 -14.4 -39.5A17.5 17.5 0 0 1 14.4 -39.5Z" fill="#c8202f"/><path d="M-24 21V-13C-24 -22 -14 -24 -9.5 -17L0 -2L9.5 -17C14 -24 24 -22 24 -13V21" fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round" stroke-width="9.5"/><path d="M-8 11.5H8L0 21Z" fill="#fff" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/><path d="M0 20V27.5C-2.5 32.5 -9 32.5 -11.5 28M0 27.5C2.5 32.5 9 32.5 11.5 28" fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round" stroke-width="3.8"/>'
fu=dict()
if hasattr(D,'TITLE'):
    _,ty,ts=D.TITLE; ty=XY((0,ty))[1]; tx=W-62-D.LEGEND[2]*D.LEGEND[4]/2; fu['title']=dict(text='里昂轨道交通线路图',x=tx,y=ty,size=ts,spacing=ts*.107,sub='Lyon Métro & Tramway Map',subSize=ts*.62,subY=ty+ts*.84,subSpacing=2)
    fu['notes']=[dict(x=tx,y=ty+ts*.84+44+27*i,size=17,anchor='middle',text=t) for i,t in enumerate(D.NOTES)]
    x,y,w,c,sc=D.LEGEND; y=XY((0,y))[1]; x=W-62-w*sc; fu['legend']=dict(x=x,bottom=y,w=w,scale=sc,layout='row',cols=c,hubLines=[C['D'],C['A'],C['B']],logo=LOGO,brand='里昂轨交',brandSub='MÉTRO & TRAMWAY',title='线路图',titleSub='System Map',linesTitle='线路号',keyTitle='图标',headH=117,titleSize=45,
        key=[dict(kind='stop',text='车站'),dict(kind='interchange',text='换乘站'),dict(kind='hub',text='换乘枢纽'),dict(kind='icons',icons=['airport','rail'],text='机场/火车站')])
    x,y=XY(D.COMPASS); fu['compass']=dict(x=x,y=y,size=98)
json.dump(dict(meta=dict(name='里昂轨道交通线路图',width=W,height=Ht),theme=dict(U.THEME,stop=dict(U.THEME['stop'],outlined=True)),terrain=terrain,lines=lines,stations=S,furniture=fu),open(OUT,'w'),ensure_ascii=False,indent=1)
print(len(S),'站',W,'x',Ht,'线宽占比 %.2f%%'%(1540/W))
