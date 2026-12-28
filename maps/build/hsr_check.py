"""走线自检：斜率、站距、站外交叉（真实的只有三处）、线擦过站。运行: python3 maps/build/hsr_check.py"""
import math, hsr_design as D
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
    P,bad,lines=layout(); [print(b) for b in bad]; E=edges(lines); n=0
    for e,l in E.items():
        a,b=e; dx,dy=P[b][0]-P[a][0],P[b][1]-P[a][1]
        if min(abs(dx),abs(dy),abs(abs(dx)-abs(dy)))>.6: print('斜率',l,a,P[a],b,P[b])
    q=[k for k in sorted(P) if k[0]!='_']
    for i,a in enumerate(q):
        for b in q[i+1:]:
            if math.dist(P[a],P[b])<43: print('点太近',a,b,round(math.dist(P[a],P[b])))
    L=[tuple(e) for e in E]
    for i,(a,b) in enumerate(L):
        for c,d in L[i+1:]:
            if {a,b}&{c,d}: 
                o=({a,b}&{c,d}).pop(); u=[x for x in (a,b) if x!=o][0]; v=[x for x in (c,d) if x!=o][0]
                ua,va=[math.atan2(P[x][1]-P[o][1],P[x][0]-P[o][0]) for x in (u,v)]
                if abs(math.remainder(ua-va,2*math.pi))<.1: print('同向重叠',o,u,v,E[frozenset((o,u))],E[frozenset((o,v))])
                continue
            p,r=P[a],(P[b][0]-P[a][0],P[b][1]-P[a][1]); q0,s=P[c],(P[d][0]-P[c][0],P[d][1]-P[c][1]); den=r[0]*s[1]-r[1]*s[0]
            if abs(den)<1e-6: continue
            t=((q0[0]-p[0])*s[1]-(q0[1]-p[1])*s[0])/den; w=((q0[0]-p[0])*r[1]-(q0[1]-p[1])*r[0])/den
            if -.01<=t<=1.01 and -.01<=w<=1.01: print('交叉',a,b,'×',c,d,E[frozenset((a,b))],E[frozenset((c,d))],tuple(round(p[z]+t*r[z]) for z in (0,1)))
        for k in q:
            if k in (a,b): continue
            p,r=P[a],(P[b][0]-P[a][0],P[b][1]-P[a][1]); L2=r[0]**2+r[1]**2; t=max(0,min(1,((P[k][0]-p[0])*r[0]+(P[k][1]-p[1])*r[1])/L2)); dd=math.dist(P[k],(p[0]+t*r[0],p[1]+t*r[1]))
            if dd<26: print('线擦过站',k,a,b,round(dd))
    print(len(q),'点',len(lines),'线')
if __name__=='__main__': check()
