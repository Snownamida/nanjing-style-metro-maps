import numpy as np, cv2, json
P='reference/nanjing-official-2026-09.jpg'
rgb=cv2.cvtColor(cv2.imread(P),cv2.COLOR_BGR2RGB).astype(int)
PAL={'1':'00a2e0','2':'c6003e','3':'009551','4':'7a6eb0','5':'ffea17','6S1':'44bcb3','7':'276c35','10':'e9c385',
     'S2':'b02c30','S3S6':'ba85b1','S7':'e99b97','S8':'eda560','S9':'f8bc28'}
out={}
for k,v in PAL.items():
    c=np.array([int(v[i:i+2],16) for i in (0,2,4)])
    m=(np.abs(rgb-c).sum(axis=2)<(36 if k!='S3S6' else 44)).astype(np.uint8)
    m[:,3200:]=0; m[:700,:]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    cv2.imwrite(f'mask_{k}.png',m*255)
    sk=cv2.ximgproc.thinning(m*255) if hasattr(cv2,'ximgproc') else None
    if sk is None:
        from skimage.morphology import skeletonize
        sk=(skeletonize(m>0)*255).astype(np.uint8)
    L=cv2.HoughLinesP(sk,1,np.pi/360,threshold=25,minLineLength=40,maxLineGap=60)
    segs=[] if L is None else [tuple(map(int,l)) for l in np.array(L).reshape(-1,4)]
    # merge collinear
    groups=[]
    for (x1,y1,x2,y2) in segs:
        th=np.arctan2(y2-y1,x2-x1)%np.pi; n=np.array([-np.sin(th),np.cos(th)]); rho=n@np.array([x1,y1])
        for g in groups:
            dth=abs(g['th']-th); dth=min(dth,np.pi-dth)
            if dth<0.035 and abs(g['n']@np.array([x1,y1])-g['rho'])<8 and abs(g['n']@np.array([x2,y2])-g['rho'])<8:
                g['pts']+= [(x1,y1),(x2,y2)]; break
        else: groups.append(dict(th=th,n=n,rho=rho,pts=[(x1,y1),(x2,y2)]))
    res=[]
    for g in groups:
        pts=np.array(g['pts']); d=np.array([np.cos(g['th']),np.sin(g['th'])]); t=pts@d
        # split by gaps >150
        order=np.argsort(t); 
        a=pts[order[0]]; b=pts[order[-1]]
        res.append((round(np.degrees(g['th']),1),tuple(map(int,a)),tuple(map(int,b)),int(t.max()-t.min())))
    res.sort(key=lambda r:-r[3])
    out[k]=res
    print(k); 
    for r in res: 
        if r[3]>50: print('  ',r)
json.dump(out,open('segs.json','w'))
