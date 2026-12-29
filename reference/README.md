# 参考资料

官方线路图的版权归各运营方所有，**不随本仓库分发**。需要重新提取版面或做像素比对时，请自行下载并放到下面的位置：

| 文件 | 来源 |
| --- | --- |
| `nanjing-official-2026-09.jpg` | [南京地铁官网的运营线路图](https://www.njmetro.com.cn/njdtweb/dtweb/images/map_new.jpg)（3635×4525）。2026-12-28 下载的仍是 2026-09 版；官网以后会原地换新版 |
| `paris/ratp-plan-metro-2026-01.pdf` | [RATP 官网的 Plan Métro](https://www.ratp.fr/sites/default/files/plans-lignes/Plans-essentiels/Plan-Metro.1772790495.pdf)（2026-01 版，矢量 PDF，SHA-256 开头 `479c126d012f99d5`） |
| `lyon/tcl-plan-lignes-fortes-2022-09.pdf` | TCL 官网的 Plan des lignes fortes（2022-09 版，矢量 PDF）。只有旧版里昂图用过，现在的图不需要它 |

仓库里保留的是从中提取或另行获取的数据：

- `paris/ratp_layout.json`、`lyon/tcl_layout.json`：从官方矢量图提取的走线、站位、换乘符号、河道轮廓（坐标数据）
- `paris/osm_lines.json`、`lyon/osm_lines.json`：OpenStreetMap 线路关系里的站序与经纬度（© OpenStreetMap contributors，ODbL）
- `lyon/osm_stops_xy.json`、`lyon/osm_rivers.json`：里昂各线站序与平面位置、河道（© OpenStreetMap contributors，ODbL）
- `osaka/osm_stops_xy.json`、`osaka/osm_rivers.json`：大阪各线站序与平面位置、河道（© OpenStreetMap contributors，ODbL）
- `beijing/stations.json`、`beijing/osm_rivers.json`：北京各线站序、英文名，车站经纬度和河道（经纬度、河道 © OpenStreetMap contributors，ODbL）
- `kyoto/osm_stops_xy.json`、`kyoto/osm_rivers.json`：京都各线站序与平面位置、河道（© OpenStreetMap contributors，ODbL）
- `tokyo/osm_stops_xy.json`、`tokyo/osm_tracks_xy.json`、`tokyo/osm_rivers_xy.json`：东京各线站序与站台位置、轨道走向、河道（© OpenStreetMap contributors，ODbL）
- `shanghai/`、`guangzhou/`、`shenzhen/`、`hangzhou/`、`chengdu/`、`chongqing/`、`japan/`：各图的 `net.json`（站序、位置、英文名）、`tracks.json`（轨道走向）、`rivers.json` 或 `coast.json`（河道、海岸）、`facts.md`（线网依据和出处）；坐标 © OpenStreetMap contributors，ODbL
- `france/`：`net.json`（站序、位置、法文站名）、`services.json`（半年里每种走法和趟数）由 SNCF 开放数据的时刻表整理，`facts.md` 是依据和出处
- `hsr/osm_lines.json`、`hsr/osm_cities.json`：中国高铁各线站序、各城市代表站的经纬度（© OpenStreetMap contributors，ODbL）
- `paris/names_zh.json`：各站的中文维基百科条目名与维基数据编号（CC BY-SA）
- `lyon/commons-carte-metro-lyon-2024.svg`：维基共享资源上的里昂地铁地理图（CC BY-SA，仅作对照）
- `sources.json`：各城市从 OpenStreetMap 取数的参数，`tools/sources/osm.py` 读它
- `paris/topology.json`：巴黎的站序、换乘处各线的次序、真实交叉，由 `tools/topology/extract.py` 生成
- `paris/ratp_words.html`：RATP 图上的文字位置，`maps/build/paris/base.py` 用
- `lyon/names_zh_wikidata.json`：里昂车站在维基数据里的中文名，定译名时参考过，脚本不读
