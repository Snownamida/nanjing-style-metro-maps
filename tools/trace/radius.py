# 逐个折点拟合圆角半径（与官方图的同色掩膜求 IoU 最大）
import cv2,numpy as np,json
ref=cv2.cvtColor(cv2.imread('reference/nanjing-official-2026-09.jpg'),cv2.COLOR_BGR2RGB).astype(int)
R=json.load(open('refined.json'))
COL={'1':'00a2e0','2':'c6003e','3':'009551','4':'7a6eb0','5':'ffea17','6':'44bcb3','7':'276c35','10':'e9c385','S1':'45bcb6','S2':'b02c30','S3':'bb88ae','S6':'b882b6','S7':'e99b97','S8':'eda560','S9':'f8bc28'}
out={}
for k,L in R.items():
    P=np.array(L['path'],float); c=np.array([int(COL[k][i:i+2],16) for i in (0,2,4)]); rs=[]
    for j in range(1,len(P)-1):
        V=P[j]; S=70
        x0,y0=(V-S).astype(int); m=(np.abs(ref[y0:y0+2*S,x0:x0+2*S]-c).sum(axis=2)<(45 if not k.startswith('S') else 60))
        v1=(P[j-1]-V); l1=np.linalg.norm(v1); v1/=l1; v2=(P[j+1]-V); l2=np.linalg.norm(v2); v2/=l2
        ang=np.arccos(np.clip(v1@v2,-1,1)); res=[]
        for r in np.arange(6,100,1.0):
            t=r/np.tan(ang/2)
            if t>min(l1,l2)*0.5 or t>S-8: break
            a=V+v1*t; b=V+v2*t; bis=(v1+v2)/np.linalg.norm(v1+v2); cen=V+bis*(r/np.sin(ang/2))
            a0=np.arctan2(*(a-cen)[::-1]); a1=np.arctan2(*(b-cen)[::-1]); d=(a1-a0+np.pi)%(2*np.pi)-np.pi
            pts=[V+v1*(S-6),a]+[cen+r*np.array([np.cos(a0+d*q/40),np.sin(a0+d*q/40)]) for q in range(41)]+[b,V+v2*(S-6)]
            img=np.zeros((2*S*4,2*S*4),np.uint8)
            cv2.polylines(img,[((np.array(pts)-[x0,y0])*4).astype(np.int32)],False,255,14*4,cv2.LINE_AA)
            img=cv2.resize(img,(2*S,2*S),interpolation=cv2.INTER_AREA)>127
            # 只在转角附近比较
            yy,xx=np.mgrid[0:2*S,0:2*S]; near=((xx+x0-V[0])**2+(yy+y0-V[1])**2)<(S-6)**2
            res.append(((img&m&near).sum()/max(1,((img|m)&near).sum()),r))
        best=max(res); base=[x for x in res if x[1]==30]
        rs.append(dict(r=best[1],iou=round(best[0],3),iou30=round(base[0][0],3) if base else None,defl=round(180-np.degrees(ang),1)))
    out[k]=rs; print(k,rs)
json.dump(out,open('radius.json','w'))
