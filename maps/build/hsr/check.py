"""走线自检：斜率、站距、站外交叉、线擦过站。运行: python3 maps/build/hsr/check.py"""
import math
from lib import checks; from hsr import design as D
HIDDEN='接进枢纽的一小段，整段藏在枢纽圆里'
KNOWN={
 '斜率 京沪 _巢 巢湖':HIDDEN,'斜率 津兴 _津二 天津':HIDDEN,'斜率 津保 _津 天津':HIDDEN,'斜率 巢马 _巢二 巢湖':HIDDEN,'斜率 广惠 _惠二 惠州':HIDDEN,
 '点太近 任丘 雄安':'都是京港台直段上的站，站名错得开','点太近 揭阳 武平':'两条线的站，站名各在一侧','点太近 河源 龙川':'都是京港台直段上的站，站名错得开',
 '交叉 合肥 泗县 × 滁州 蚌埠':'真实交叉','交叉 _常 江阴 × 常州 无锡':'真实交叉','交叉 白洋淀 霸州 × 雄安 霸州北':'真实交叉',
 '交叉 _张 江阴 × 南通 张家港':'两线并入同一段','同向重叠 张家港 _张 南通':'两线并入同一段',
 '同向重叠 惠州 东莞南 深圳':'并排两条线，画图时左右错开，中间留白缝','同向重叠 深圳 东莞南 惠州':'同上','线擦过站 东莞南 惠州 深圳':'同上：沿海通道不停东莞南，成图上离站 17.5 px',
 '线擦过站 含山 _含 _巢':'京沪通道不停含山，离站 18 px，不碰站点','线擦过站 含山 _含 芜湖':'同上，离站 23 px',
 '线擦过站 霸州 _兴 大兴机场':'津兴不停霸州，离站 19 px，不碰站点','线擦过站 霸州 _兴 _津二':'同上',
}
def layout():
    P=dict(D.FIX); bad=[]; lines={**D.M,**{k:[v] for k,v in D.R.items()}}
    for l,ls in lines.items():
        for s in ls:
            s=s.split(); ix=[i for i,k in enumerate(s) if k in D.FIX]
            for e in (s[0],s[-1]):
                if e not in D.FIX: bad.append((l,'端点没定',e))
            for i,j in zip(ix,ix[1:]):
                a,b=P[s[i]],P[s[j]]
                for t in range(i+1,j):
                    q=tuple(a[c]+(b[c]-a[c])*(t-i)/(j-i) for c in (0,1))
                    if s[t] in P and math.dist(P[s[t]],q)>1: bad.append((l,'两线对不上',s[t],P[s[t]],q))
                    P[s[t]]=q
    return P,bad,lines
def edges(lines):
    E={}
    for l,ls in lines.items():
        for s in ls:
            s=s.split()
            for a,b in zip(s,s[1:]): E.setdefault(frozenset((a,b)),[]).append(l)
    return E
def check():
    P,bad,lines=layout(); say=checks.Report(KNOWN); [say(*b) for b in bad]; E=edges(lines)
    near=lambda k,a,b: any(k in s[max(0,i-2):i+4] for ls in lines.values() for s in map(str.split,ls) for i in range(len(s)-1) if {s[i],s[i+1]}=={a,b})   # 同一条线上紧挨着的站，本来就近
    for e,l in E.items():
        a,b=sorted(e); dx,dy=P[b][0]-P[a][0],P[b][1]-P[a][1]
        if min(abs(dx),abs(dy),abs(abs(dx)-abs(dy)))>.6: say('斜率','/'.join(l),a,b,P[a],P[b])
    q=[k for k in sorted(P) if k[0]!='_']
    for i,a in enumerate(q):
        for b in q[i+1:]:
            if math.dist(P[a],P[b])<43: say('点太近',a,b,round(math.dist(P[a],P[b])))
    L=sorted(tuple(sorted(e)) for e in E)
    for i,(a,b) in enumerate(L):
        for c,d in L[i+1:]:
            if {a,b}&{c,d}: 
                o=({a,b}&{c,d}).pop(); u=[x for x in (a,b) if x!=o][0]; v=[x for x in (c,d) if x!=o][0]
                ua,va=[math.atan2(P[x][1]-P[o][1],P[x][0]-P[o][0]) for x in (u,v)]
                if abs(math.remainder(ua-va,2*math.pi))<.1: say('同向重叠',o,*sorted((u,v)),E[frozenset((o,u))],E[frozenset((o,v))])
                continue
            p,r=P[a],(P[b][0]-P[a][0],P[b][1]-P[a][1]); q0,s=P[c],(P[d][0]-P[c][0],P[d][1]-P[c][1]); den=r[0]*s[1]-r[1]*s[0]
            if abs(den)<1e-6: continue
            t=((q0[0]-p[0])*s[1]-(q0[1]-p[1])*s[0])/den; w=((q0[0]-p[0])*r[1]-(q0[1]-p[1])*r[0])/den
            if -.01<=t<=1.01 and -.01<=w<=1.01: say('交叉',a,b,'×',c,d,E[frozenset((a,b))],E[frozenset((c,d))],tuple(round(p[z]+t*r[z]) for z in (0,1)))
        for k in q:
            if k in (a,b) or near(k,a,b): continue
            p,r=P[a],(P[b][0]-P[a][0],P[b][1]-P[a][1]); L2=r[0]**2+r[1]**2; t=max(0,min(1,((P[k][0]-p[0])*r[0]+(P[k][1]-p[1])*r[1])/L2)); dd=math.dist(P[k],(p[0]+t*r[0],p[1]+t*r[1]))
            if dd<26: say('线擦过站',k,a,b,round(dd))
    say.done(f'核对完 {len(q)} 点 {len(lines)} 线')
if __name__=='__main__': check()
