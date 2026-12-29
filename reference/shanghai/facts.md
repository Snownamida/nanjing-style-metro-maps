# 上海：站名、线色核对

截止 2026-12-29。站序和位置取自 OpenStreetMap，取数参数在 `reference/sources.json` 的 `shanghai`。申通地铁官网从本机打不开，改用下面两份官方资料核对：

- **[线网图]** 申通地铁《上海轨道交通网络示意图》D202412-1，上海市政府英文网刊登：[页面](https://english.shanghai.gov.cn/en-Latest-WhatsNew/20240924/b625d488216241f78f743cd87a40df0c.html)、[原图](https://english.shanghai.gov.cn/cmsres/06/064cda3a1df440ddb6035fd46311a74e/35aa516725ca558fea71522489cbc876.jpg)。2024 年 12 月版，没找到更新的
- **[色号]** 上海市地方标准《城市轨道交通导向标识系统设计规范（征求意见稿）》附录 A 的 CMYK 色号：[公示页](https://fw.scjgj.sh.gov.cn/shaic/ask!toOnlineFaqResultDetailPage.action?id=0000009a202511050001)。没查到正式发布版

## 英文站名

逐站比过，410 站在线网图上。拼写按线网图改了六站：外环路 Waihuanlu、张江高科 Zhangjiang High-Tech Park、岚皋路 Langao Road、下南路 Xia'nan Road、上海科技馆 Shanghai Science & Technology Museum、华东理工大学 East China University of Science and Technology。

格式没有照搬：线网图把 Road 缩成 Rd.，把方位词写成后置的 (W)、(S)；站台标牌写全称、方位词在前（如长江西路 West Changjiang Road），图上按标牌的写法。

18 号线二期的康文路、爱辉路、长江西路、通南路按[市政府英文网报道](https://english.shanghai.gov.cn/en-Latest-WhatsNew/20251223/43ad9e0a91d74169a5f13f671c38bdb6.html)和站台标牌照片核对过。蟠祥路·国家会计学院的英文全称没有见到官方原文。

## 线路颜色

官方只有 CMYK，图上用的是按印刷配置换算的近似值，不是官方公布的网页色值。原来取自 OpenStreetMap 的颜色里，2、5、10、14、16、17 号线、浦江线、磁浮线、机场线偏差较大，已按换算色改；其余相差很小，没有动。

- 机场线官方是灰色双线，图上用灰色条纹
- 磁浮线官方是绿、橙两色并排，图上只用绿色
- 浦江线号牌的字改成深色，是为了在浅灰底上看得清，不是官方规定

## 没有画的站

14 号线龙居路站：列车不停靠，中英文维基都列为未开通，线网图上也没有。OpenStreetMap 的线路关系里有它，取数时去掉（`drop`）。没有查到官方公告。
