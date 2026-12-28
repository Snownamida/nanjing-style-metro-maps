"""图上的线线交叉、过河，与 OSM 轨道真实几何逐条核对。
合并成一个符号的几个站（tokyo/design.py 的 MERGE）当作同一站：符号里面怎么交叉不算。"""
import json, math, os, sys
H0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REF = os.path.join(H0, '..', '..', 'reference', 'tokyo')
from lib import checks; from tokyo import design as D
n=json.load(open(REF + '/osm_stops_xy.json')); SEQ=n['lines']; pos=n['pos']; M=json.load(open(os.path.join(H0, '..', 'tokyo.json'))); S=M['stations']
def x(a,b,c,d):
    r=(b[0]-a[0],b[1]-a[1]); s=(d[0]-c[0],d[1]-c[1]); D=r[0]*s[1]-r[1]*s[0]
    if abs(D)<1e-9: return None
    t=((c[0]-a[0])*s[1]-(c[1]-a[1])*s[0])/D; u=((c[0]-a[0])*r[1]-(c[1]-a[1])*r[0])/D
    return (a[0]+t*r[0],a[1]+t*r[1]) if 0<=t<=1 and 0<=u<=1 else None
MAIN={b:a for a,v in D.MERGE.items() for b in v}; main=lambda k: MAIN.get(k,k); GROUP={a:[a]+v for a,v in D.MERGE.items()}; group=lambda k: GROUP.get(main(k),[k])
BOTH='两段共用车站，图上的交叉收在换乘符号里'; WOVEN='并行线在真实轨道上来回交叉，图上并排画'
KNOWN={
 'C[日比谷–霞ケ関] × M[銀座–霞ケ関]':BOTH,'F[池袋–雑司が谷] × Y[東池袋–池袋]':BOTH,'G[赤坂見附–青山一丁目] × Z[永田町–青山一丁目]':BOTH,
 'JY[有楽町–東京] × M[東京–銀座]':BOTH,'M[中野坂上–新中野] × Mb[中野坂上–中野新橋]':BOTH,
 'F[千川–要町] × Y[千川–要町]':WOVEN,'I[大手町–神保町] × Z[大手町–神保町]':WOVEN,'N[市ケ谷–飯田橋] × Y[市ケ谷–飯田橋]':WOVEN,
 'C[新御茶ノ水–湯島] × M[御茶ノ水–淡路町]':'真实交叉，离新御茶ノ水站不到 420 米，算进了合并站；图上画在符号外面，没有错',
 'C 北千住–町屋 隅田川':'河道数据缺了一段，图是对的'}
report=checks.Report(KNOWN)
real={}   # 线 → [(边, 折线)]
for l, ways in json.load(open(REF + '/osm_tracks_xy.json')).items():
    ch=[]
    for g in ways:
        if ch:
            if len(ch)==len(first) and min(math.dist(ch[0],g[0]),math.dist(ch[0],g[-1]))<min(math.dist(ch[-1],g[0]),math.dist(ch[-1],g[-1])): ch=ch[::-1]
            if math.dist(ch[-1],g[-1])<math.dist(ch[-1],g[0]): g=g[::-1]
        else: first=g
        ch+=g
    s=SEQ[l]; pp=[]
    for i,k in enumerate(s):
        q=[p[1:] for p in pos[k] if p[0]==l]; pp.append(q)
    # 动态规划：站依次落到折线上（两个方向都试）
    best=None
    for c in (ch,ch[::-1]):
        INF=1e18; N_=len(c); cost=[0]*N_; back=[]
        for q in pp:
            d=[min(math.dist(v,z) for z in q)**2 for v in c]; nb=[0]*N_; m=INF; mi=0; nc=[0]*N_
            for j in range(N_):
                if cost[j]<m: m=cost[j]; mi=j
                nc[j]=m+d[j]; nb[j]=mi
            cost=nc; back.append(nb)
        j=min(range(N_),key=lambda j:cost[j]); tot=cost[j]; idx=[]
        for nb in back[::-1]: idx.append(j); j=nb[j]
        if best is None or tot<best[0]: best=(tot,c,idx[::-1])
    tot,c,idx=best; 
    if tot/len(s)>150**2: print('投影偏大',l,round(math.sqrt(tot/len(s))),'m',len(ch))
    real[l]=[((s[i],s[i+1]),c[idx[i]:idx[i+1]+1]) for i in range(len(s)-1)]
def expand(path):
    out=[]
    for it in path:
        if isinstance(it,str): out.append((it,(S[it]['x'],S[it]['y'])))
        elif isinstance(it,list): out.append((None,tuple(it[:2])))
        else: k=it['s']; out.append((k,(S[k]['x']+it.get('dx',0),S[k]['y']+it.get('dy',0))))
    return out
def edges(path):
    p=expand(path); res=[]; cur=None; pts=[]
    for i,(k,q) in enumerate(p):
        if k:
            if cur: res.append(((cur,k),pts+[q]))
            cur=k; pts=[q]
        else: pts.append(q)
    return res
mine={}
for L in M['lines']:
    mine[L['id']]=edges(L['path'])
    for b in L.get('branches',[]): mine['Mb']=edges(b['path'])
def cross(D,far):
    out={}; ls=sorted(D)
    for i,a in enumerate(ls):
        for b in ls[i+1:]:
            for ea,pa in D[a]:
                for eb,pb in D[b]:
                    c=0
                    for u,v in zip(pa,pa[1:]):
                        for w,z in zip(pb,pb[1:]):
                            q=x(u,v,w,z)
                            if q and not any(near(k,q,far) for k in {main(k) for k in ea}&{main(k) for k in eb}): c+=1; at_[(a,b,frozenset(ea),frozenset(eb))]=q
                    if c%2: out[(a,b,frozenset(ea),frozenset(eb))]=c
    return out
at_={}
nr=lambda k,q,f: any(math.dist(p[1:],q)<f for g in group(k) for p in pos[g])
nm=lambda k,q,f: any(math.dist((S[g]['x'],S[g]['y']),q)<max(S[g].get('r',0),22)+f for g in group(k))
near=nr; A=cross(real,420); near=nm; B=cross(mine,8)
f=lambda c:f"{c[0]}[{'–'.join(sorted(c[2]))}] × {c[1]}[{'–'.join(sorted(c[3]))}]"
for c in sorted(set(B)-set(A),key=f): report('图上多出交叉',f(c))
for c in sorted(set(A)-set(B),key=f): report('图上缺少交叉',f(c))
# 过河
W=json.load(open(REF + '/osm_rivers_xy.json'))
ox,oy=(S['大手町']['x']-D.P['大手町'][0],S['大手町']['y']-D.P['大手町'][1]) if '大手町' in D.P else (0,0)   # 设计坐标 → 成图坐标
rv={'隅田川':[(p[0]+ox,p[1]+oy) for p in D.RIVERS[0][0]],'荒川':[(p[0]+ox,p[1]+oy) for p in D.RIVERS[1][0]]}
for l in real:
    mm={}
    for e,p in mine[l]: mm.setdefault(frozenset(e),[]).append(p)
    assert sorted(map(sorted,(e for e,_ in real[l])))==sorted(map(sorted,(e for e,_ in mine[l]))),l   # 站序
    for e,pr in real[l]:
        pm=mm[frozenset(e)][0]
        for k in W:
            c=sum(1 for w in W[k] for u,v in zip(w,w[1:]) for a,b in zip(pr,pr[1:]) if x(u,v,a,b)); m=sum(1 for u,v in zip(rv[k],rv[k][1:]) for a,b in zip(pm,pm[1:]) if x(u,v,a,b))
            if c%2!=m%2: report('过河不一致',l,'–'.join(e),k,'真实',c,'图上',m)
report.done(f'核对完，真实交叉 {len(A)} 图上 {len(B)} 一致 {len(set(A)&set(B))}')
