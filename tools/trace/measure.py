# 比较官方图与渲染图里每个站名的紧致包围盒，给出系统性偏移
import json,cv2,numpy as np,sys
b=json.load(open('built2.json'))
ren=cv2.cvtColor(cv2.imread('out/nanjing.png'),cv2.COLOR_BGR2RGB).astype(int)
dx=[];dy=[];dw=[];dh=[];edy=[];bad=[]
for n in b['nodes']:
    if 'zh_tight' not in n: continue
    x,y,w,h=n['zh_tight']; reg=ren[y-6:y+h+6,x-8:x+w+8]
    g=(reg.max(axis=2)-reg.min(axis=2)<14)&(reg.max(axis=2)<150)
    if g.sum()<30: bad.append(n['name']); continue
    ys,xs=np.nonzero(g); rx=x-8+xs.min(); ry=y-6+ys.min(); rw=xs.max()-xs.min()+1; rh=ys.max()-ys.min()+1
    dx.append(rx-x); dy.append(ry-y); dw.append(rw-w); dh.append(rh-h)
    if abs(rx-x)>4 or abs(rw-w)>6: bad.append((n['name'],int(rx-x),int(rw-w)))
    if 'en_tight' in n:
        x,y,w,h=n['en_tight']; reg=ren[y-6:y+h+6,x-6:x+w+6]
        g=(reg.max(axis=2)-reg.min(axis=2)<14)&(reg.max(axis=2)<190)
        if g.sum()>10:
            ys,xs=np.nonzero(g); edy.append(y-6+ys.min()-y)
print('zh: dx med %.1f dy med %.1f dw med %.1f dh med %.1f | en dy med %.1f'%tuple(map(np.median,(dx,dy,dw,dh,edy))))
print('outliers',bad[:40])
