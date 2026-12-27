import numpy as np, cv2, json
P='reference/nanjing-official-2026-09.jpg'
rgb=cv2.cvtColor(cv2.imread(P),cv2.COLOR_BGR2RGB).astype(int)
H,W=rgb.shape[:2]
def hx(v): return np.array([int(v[i:i+2],16) for i in (0,2,4)])
LINES={
 '1': dict(cols=['00a2e0'],path=[(1945,1290),(1563,1703),(1563,2490),(2051,3171),(2424,3171),(2556,3356)]),
 '2': dict(cols=['c6003e'],path=[(862,2963),(1305,2963),(1305,2660),(1193,2548),(1193,2028),(2245,2028),(2790,1572)]),
 '3': dict(cols=['009551'],path=[(644,1244),(1258,1244),(1719,1705),(1719,3590)]),
 '4': dict(cols=['7a6eb0'],path=[(1144,1853),(2700,1853),(2986,1613),(2986,1474)]),
 '5': dict(cols=['ffea17'],path=[(1320,1450),(1253,1535),(1253,1686),(1438,1686),(1438,2191),(2045,2191),(2045,3345),(1494,3345)]),
 '6': dict(cols=['44bcb3'],path=[(2580,1366),(1975,1366),(1874,1475),(1874,2485),(1716,2704)]),
 '7': dict(cols=['276c35'],path=[(2396,1474),(1594,1474),(1313,1755),(1313,2540),(1193,2660),(1193,3035)]),
 '10':dict(cols=['e9c385'],path=[(155,2420),(155,2147),(1074,2147),(1074,2489),(2640,2489)]),
 'S1':dict(cols=['45bcb6','b4dcdb'],path=[(1716,2704),(1494,3032),(1494,3744),(1800,3744)]),
 'S2':dict(cols=['b02c30','e3cfd8'],path=[(1193,3035),(1193,4320)]),
 'S3':dict(cols=['bb88ae','d6d3e4'],path=[(1716,2705),(1011,2705),(1011,3139),(397,3139),(397,3960)]),
 'S6':dict(cols=['b882b6','f1e6ec'],path=[(2356,1941),(3079,1941),(3079,2870)]),
 'S7':dict(cols=['e99b97','eadee0'],path=[(1800,3744),(2574,3744),(2574,4320)]),
 'S8':dict(cols=['eda560','f4cea8'],path=[(3116,910),(1278,910),(1008,1238),(1008,1464)]),
 'S9':dict(cols=['f8bc28','fcecd3'],path=[(1494,3744),(1494,4320)]),
}
def mask_for(cols,tol=40):
    m=np.zeros((H,W),bool)
    for c in cols: m|=np.abs(rgb-hx(c)).sum(axis=2)<tol
    return m
out={}
for k,L in LINES.items():
    m=mask_for(L['cols'][:1],tol=40 if len(L['cols'])==1 else 26)
    ys,xs=np.nonzero(m); pts=np.stack([xs,ys],1).astype(float)
    path=np.array(L['path'],float); fits=[]; widths=[]
    for a,b in zip(path[:-1],path[1:]):
        d=b-a; ln=np.linalg.norm(d); d/=ln; n=np.array([-d[1],d[0]])
        rel=pts-a; t=rel@d; s=rel@n
        trim=min(45,ln*0.25)
        sel=(t>trim)&(t<ln-trim)&(np.abs(s)<(22 if len(L['cols'])==1 else 13))
        q=pts[sel]
        if len(q)<50: fits.append((a,d)); widths.append(0); continue
        c=q.mean(0); u,sv,vt=np.linalg.svd(q-c,full_matrices=False); dd=vt[0]
        if dd@d<0: dd=-dd
        # snap near-exact axis
        ang=np.degrees(np.arctan2(dd[1],dd[0]))
        for snap in (0,90,-90,180,-180):
            if abs(ang-snap)<0.8: dd=np.array([np.cos(np.radians(snap)),np.sin(np.radians(snap))])
        nn=np.array([-dd[1],dd[0]])
        sd=(q-c)@nn
        # width: robust extent
        widths.append(float(np.percentile(sd,99)-np.percentile(sd,1)))
        c=c+nn*((np.percentile(sd,99)+np.percentile(sd,1))/2)
        fits.append((c,dd))
    V=[path[0]]
    for (c1,d1),(c2,d2) in zip(fits[:-1],fits[1:]):
        A=np.array([d1,-d2]).T
        if abs(np.linalg.det(A))<1e-6: V.append((c1+c2)/2); continue
        t=np.linalg.solve(A,c2-c1); V.append(c1+d1*t[0])
    V.append(path[-1])
    # project endpoints on first/last fitted line
    c,d=fits[0]; V[0]=c+d*((V[0]-c)@d)
    c,d=fits[-1]; V[-1]=c+d*((V[-1]-c)@d)
    V=np.array(V)
    out[k]=dict(path=[[round(float(x),1),round(float(y),1)] for x,y in V],widths=[round(w,1) for w in widths],
                angles=[round(float(np.degrees(np.arctan2(d[1],d[0]))),2) for c,d in fits])
    print(k,out[k])
json.dump(out,open('refined.json','w'),indent=1)
