import json,numpy as np
b=json.load(open('built2.json')); nodes=b['nodes']; ref=json.load(open('refined.json')); seqs=b['lineseq']
EN={'南京站':'NANJING RAILWAY STATION','南京南站':'NANJINGNAN RAILWAY STATION','南医大·江苏经贸学院':'NMU/JIETT','南京交院':'NJCI','奥体东':'OLYMPIC STADIUM EAST',
'南京林业大学新庄':'NFU/XINZHUANG','明发广场':'MINGFAGUANGCHANG','兴智街':'XINGZHIJIE','市中医院':'NANJING HOSPITAL OF C.M.','梦都大街东':'MENGDUDAJIEDONG',
'临江·青奥体育公园':'LINJIANG/YOGSP','河海大学·佛城西路':'HHU/FOCHENGXILU','禄口机场':'LUKOU INTERNATIONAL AIRPORT','景明佳园':'JINGMINGJIAYUAN','石湫':'SHIQIU',
'南京工业大学':'NANJING TECH','湖南路·安工大':'HUNANLU/ANGONGDA','湖北路·二中':'HUBEILU/ERZHONG','中国药科大学':'CPU','西安门':"XI'ANMEN",'吉祥庵':"JIXIANG'AN",
'马鞍山经开区':"MA'ANSHANJINGKAIQU",'红山动物园':'HONGSHAN ZOO','南大仙林校区':'NJU XIANLIN CAMPUS','东大成贤学院':'SEU CHENGXIAN COLLEGE','东大九龙湖校区':'SEU JIULONGHU CAMPUS',
'南京西站':'NANJINGXI RAILWAY STATION','奥体中心':'OLYMPIC STADIUM','雨花经济开发区':'YUHUA JINGJI DEVELOPMENT ZONE','江宁滨江开发区':'JIANGNING BINJIANG DEVELOPMENT ZONE',
'小行':'XIAOHANG','卡子门':'KAZIMEN','长芦':'CHANGLU','绿博园':'LÜBOYUAN','大校场':'DAJIAOCHANG','梦都大街':'MENGDUDAJIE','泉都大街':'QUANDUDAJIE',
'六合开发区':'LUHE DEVELOPMENT ZONE','信息工程大学':'NUIST','高新开发区':'GAOXIN DEVELOPMENT ZONE'}
COL={'1':'#00a2e0','2':'#c6003e','3':'#009551','4':'#7a6eb0','5':'#ffea17','6':'#44bcb3','7':'#276c35','10':'#e9c385',
 'S1':'#45bcb6','S2':'#b02c30','S3':'#bb88ae','S6':'#b882b6','S7':'#e99b97','S8':'#eda560','S9':'#f8bc28'}
PALE={'S1':'#b4dcdb','S2':'#e3cfd8','S3':'#d6d3e4','S6':'#f1e6ec','S7':'#eadee0','S8':'#f4cea8','S9':'#fcecd3'}
BADGES={'1':[(1966,1248),(2546,3378)],'2':[(2806,1527),(815,2941)],'3':[(596,1224),(1705,3609)],'4':[(2975,1413),(1097,1830)],'5':[(1310,1388),(1455,3276)],
 '6':[(2616,1344),(1841,2632)],'7':[(2430,1452),(1212,2993)],'10':[(131,2388),(2681,2467)],'S1':[(1871,2632),(1749,3682)],'S2':[(1212,3049),(1212,3764)],
 'S3':[(1923,2632),(377,3986)],'S6':[(2279,1904),(3056,2897)],'S7':[(1808,3682),(2552,4346)],'S8':[(3161,888),(985,1485)],'S9':[(1431,3761),(1471,4346)]}
ICONS={'南京站':(['rail','coach'],(1597,1644)),'南京南站':(['rail','coach'],(1745,2685)),'句容':(['rail'],(3096,2854)),'禄口机场':(['airport'],(1534,3761)),'姑孰':(['rail','coach'],(1049,4229))}
RAD={('2',1):27,('4',2):22,('5',6):25,('7',2):37,('10',3):28}  # 拟合出的非默认圆角半径
def sid(n):
    if n['name']=='竹山路' and '5' in n['lines']: return '竹山路@5'
    return n['name']
def proj(path,p):
    best=(1e9,None,0);T=0
    for a,bb in zip(path[:-1],path[1:]):
        d=bb-a;ln=np.linalg.norm(d);d=d/ln;t=np.clip((p-a)@d,0,ln);q=a+d*t;dd=np.hypot(*(q-p))
        if dd<best[0]: best=(dd,q,T+t)
        T+=ln
    return best
stations={}
by={}
for n in nodes: by[sid(n)]=n
# single-line stops: snap onto fitted line
for n in nodes:
    if len(n['lines'])==1 and n['kind']!='interchange':
        d,q,t=proj(np.array(ref[n['lines'][0]]['path']),np.array([n['x'],n['y']]))
        if d<3: n['x'],n['y']=round(float(q[0]),1),round(float(q[1]),1)
for n in nodes:
    i=sid(n); s=dict(name=n['name'],en=EN.get(n['name'],n['py']),x=n['x'],y=n['y'])
    if '·' in n['name'] and n['name'] not in EN:
        from pypinyin import lazy_pinyin
        s['en']='/'.join(''.join(lazy_pinyin(p)).upper() for p in n['name'].split('·'))
    k=n['kind']
    if n['name'] in('南京站','南京南站'): k='hub'
    elif k=='interchange':
        c=n['cap']; 
        if abs(c['iw']-36)>1.2 or abs(c['ih']-16)>1.2: s['w']=round(c['iw']+2,1); s['h']=round(c['ih'],1)
        s['angle']=round(c['angle'],1)
    elif k=='terminal' and n.get('d',0)<14: k='stop'
    s['kind']=k
    if 'zh_tight' in n:
        x,y,w,h=n['zh_tight']
        if x>n['x']+2: a='start';ax=x
        elif x+w<n['x']-2: a='end';ax=x+w
        else: a='middle';ax=x+w/2
        s['label']=dict(dx=round(ax-n['x'],1),dy=round(y-n['y'],1),anchor=a)
        nat=sum(0.5 if c=='·' else 1 for c in n['name'])*21
        if w/nat<0.94: s['label']['sx']=round(max(0.5,(w+1)/nat),3)
        if 'en_tight' in n and s['label'].get('sx',1)<0.8:
            cw=sum(0.36 if c in 'IJ' else 0.86 if c in 'MW' else 0.3 if c in " /'" else 0.68 for c in s['en'])*8.3
            r=n['en_tight'][2]/cw
            if r<0.8: s['label']['subSx']=round(r,3)
    if n['name'] in ICONS:
        ic,(ix,iy)=ICONS[n['name']]; s['icons']=ic; s['iconAt']=dict(dx=round(ix-n['x'],1),dy=round(iy-n['y'],1))
    stations[i]=s
stations['南京南站']['note']='| NANJING SOUTH RAILWAY STATION |'
stations['竹山路@5']['name']='竹山路'
def setlab(i,ax,top,a):
    s=stations[i]; s['label']=dict(dx=round(ax-s['x'],1),dy=round(top-s['y'],1),anchor=a)
setlab('南京南站',1829,2689,'start'); stations['南京南站']['label']['subSize']=9.6; setlab('中国药科大学',2578,3343,'start'); setlab('吉印大道',1478,3356,'end'); setlab('黄梅',3094,2296,'start')
lines=[]
ORDER=['1','2','3','4','5','6','7','10','S1','S2','S3','S6','S7','S8','S9']
for k in ORDER:
    path=np.array(ref[k]['path']); items=[]
    cum=[0]
    for a,bb in zip(path[:-1],path[1:]): cum.append(cum[-1]+np.linalg.norm(bb-a))
    for nm in seqs[k]:
        i=nm if not (nm=='竹山路' and k=='5') else '竹山路@5'
        n=by[i]; d,q,t=proj(path,np.array([n['x'],n['y']]))
        off=q-np.array([n['x'],n['y']])
        it=i if np.hypot(*off)<0.35 else dict(s=i,dx=round(float(off[0]),1),dy=round(float(off[1]),1))
        items.append((t,it))
    t0,t1=items[0][0],items[-1][0]
    for j in range(1,len(path)-1):
        if t0<cum[j]<t1:
            pt=[round(float(path[j][0]),1),round(float(path[j][1]),1)]
            if (k,j) in RAD: pt.append(RAD[(k,j)])
            items.append((cum[j],pt))
    items.sort(key=lambda z:z[0])
    L=dict(id=k,name=k,color=COL[k],style='suburban' if k.startswith('S') else 'urban',path=[it for _,it in items])
    L['z']=len(ORDER)-ORDER.index(k)
    if k in PALE: L['pale']=PALE[k]
    L['badges']=[dict(x=x,y=y) for x,y in BADGES[k]]
    if k=='S2': L['alias']='宁马线'; L['badges']+= [dict(x=1212,y=3830,text='宁马线'),dict(x=1142,y=4346,text='宁马线')]
    lines.append(L)
LOGO='<g transform="scale(0.74)"><g fill="#d7392b">'+''.join(f'<circle cx="{38*np.sin(a):.1f}" cy="{-38*np.cos(a):.1f}" r="27"/>' for a in np.arange(5)*2*np.pi/5)+'<circle r="36"/></g><circle r="30" fill="#fff"/><path d="M-19 21V-4a19 19 0 0 1 38 0V21h-11V-4a8 8 0 0 0-16 0V21z" fill="#d7392b"/><rect x="-4.5" y="-12" width="9" height="33" fill="#d7392b"/></g>'
m=dict(meta=dict(name='南京地铁运营线路图',width=3635,height=4525,source='南京地铁官网 njmetro.com.cn/njdtweb/dtweb/images/map_new.jpg（2026-09 版）'),theme='nanjing',
 terrain=[
  dict(type='water',points=[[3660,1073],[1462,1073],[634,2085],[634,4560],[720,4560],[720,2877],[757,2821],[757,2085],[1451,1183],[3660,1183]],r=10,
       label=dict(text='长江',x=2866,y=1128,size=38,spacing=24)),
  dict(type='water',points=[[634,4000],[720,4000],[720,4560],[634,4560]],label=dict(text='长江',x=677,y=3632,size=40,spacing=22,vertical=True)),
  dict(type='island',rect=[1515,1106,358,41],r=9),
  dict(type='island',points=[[695,2090],[803,1957],[829,1957],[829,1975],[739,2088],[739,2291],[728,2302],[705,2302],[695,2291]],r=6),
  dict(type='lake',rect=[1586,1700,109,127],r=28,label=dict(text='玄武湖',x=1640,y=1764,size=17,spacing=2)),
  dict(type='hill',rect=[2078,1893,205,74],label=dict(text='紫金山',x=2143,y=1923,size=16,spacing=1)),
  dict(type='hill',rect=[-45,2652,115,48]),
 ],
 lines=lines,stations=stations,
 transfers=[{'type':'walk','from':'竹山路','to':'竹山路@5','via':[[2020,3195]],'iconAt':[1984,3148]}],
 furniture=dict(
  title=dict(text='南京地铁运营线路图',x=1763,y=372,size=262,spacing=24,sub='Nanjing Metro System Map',subSize=152,subY=528,subSpacing=4),
  compass=dict(x=3429,y=2330,size=118),
  legend=dict(x=3257,y=2421,w=334,h=1905,headH=117,logo=LOGO,brand='南京地铁',brandSub='NANJING METRO',title='运营线路图',titleSub='System Map',linesTitle='地铁线路号',keyTitle='图标',titleSize=45)))
m['furniture']['notes']=[dict(x=61,y=m['meta']['height']-45,size=20,text='依据南京地铁官网 2026-09 版 · 复刻制图：两杯抹茶牛奶')]
json.dump(m,open('maps/nanjing.json','w'),ensure_ascii=False,indent=1)
print(len(stations),'stations',len(lines),'lines')
