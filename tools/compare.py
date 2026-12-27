#!/usr/bin/env python3
"""把渲染结果与参考图逐像素比对。
用法: python3 tools/compare.py <reference> <render.png> <outdir> [x,y,w,h ...]
输出: 整图差异热力图 diff.jpg、指标，以及每个裁剪区的 参考|渲染|叠加 三联图。"""
import sys, os, numpy as np, cv2
ref=cv2.imread(sys.argv[1]); ren=cv2.imread(sys.argv[2]); out=sys.argv[3]; os.makedirs(out,exist_ok=True)
if ren.shape!=ref.shape: ren=cv2.resize(ren,(ref.shape[1],ref.shape[0]),interpolation=cv2.INTER_AREA)
d=np.abs(ref.astype(int)-ren.astype(int)).sum(axis=2)
print('mean abs diff / channel: %.2f'%(d.mean()/3))
for t in (60,150,300): print('pixels differing by >%d: %.2f%%'%(t,(d>t).mean()*100))
ink_ref=(ref.min(axis=2)<235); ink_ren=(ren.min(axis=2)<235)
print('ink IoU: %.3f'%((ink_ref&ink_ren).sum()/max(1,(ink_ref|ink_ren).sum())))
heat=cv2.applyColorMap(np.clip(d/3,0,255).astype(np.uint8),cv2.COLORMAP_INFERNO)
cv2.imwrite(os.path.join(out,'diff.jpg'),cv2.resize(heat,None,fx=0.4,fy=0.4,interpolation=cv2.INTER_AREA))
for k,a in enumerate(sys.argv[4:]):
    x,y,w,h=map(int,a.split(','))
    A=ref[y:y+h,x:x+w]; B=ren[y:y+h,x:x+w]
    # 叠加：参考图进红通道、渲染图进青通道，完全重合处呈灰色
    ga=cv2.cvtColor(A,cv2.COLOR_BGR2GRAY); gb=cv2.cvtColor(B,cv2.COLOR_BGR2GRAY)
    ov=np.dstack([gb,gb,ga])
    sep=np.full((h,6,3),255,np.uint8)
    cv2.imwrite(os.path.join(out,'crop%d.png'%k),np.hstack([A,sep,B,sep,ov]))
