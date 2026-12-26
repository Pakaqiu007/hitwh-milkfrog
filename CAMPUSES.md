# 奶蛙出发 · 跨校区漫游

打开 dist/HIT-Three-Campuses.html，进入自由探索后按 M。威海、深圳、本部一校、本部二校共用同一个可玩世界。本部一校页也包含科学园和建筑东区。威海南门出来向东沿联络道经过深圳大学城入口，继续前行进入本部二校区，沿路向南转到西门。校区间距离、拼接道路和方向为游玩设计，不能用作实际导航。

本地版本使用 [liwenyu2002/hit-campus-3d](https://github.com/liwenyu2002/hit-campus-3d) 的模型数据，经过坐标适配后与已有建筑共用 Three.js 场景。未找到涵盖整个项目的再发布许可，公开分发前请核对授权。

## 本地资产

模型来源版本为 2da67c7b49e282e741d3d5d31a19d1024b076121。游戏仅加载本地数据，无需打开上游站点。

- resources/model/district0.js 的明德、格物、管理、理学、致知、诚意、游泳馆、科技大厦、西苑餐厅和校医院几何已转换到 assets/data/district0.json。保留顶点颜色、贴图坐标和对应材质图像，按原游戏建筑范围缩放，以近地三角形栅格辅助原有碰撞。src/main51.js 的门厅和灯具等构件已在 src/harbin1.js 适配。
- resources/model/district1.js 的 55 个建筑及场地节点、106 组实例由 assets/data/harbin2.json 保存。src/harbin2.js 实例化并挂到当前 Three.js 场景。地面通行基于 25 厘米网格和游戏道路。
- src/regions/sz 的 abc、cde、fg、research、lab、dorm、canteen、design 模块适配到 src/shenzhen.js。H 主楼和火箭继续使用实拍校对版。
- 上游页面交互、光照系统与室内路线未整体移植。各楼局部材质和比例会与上游展示不同。游戏以地面探索为主。

## 场景依据

- 本部一校沿用原有本部 GLB，按[校方航拍](https://zsb.hit.edu.cn/2022/0320/c23855a404066/page.htm)和[暖廊实景](https://news.hit.edu.cn/2024/1127/c1510a236912/page.htm)补齐空中暖廊外观。灯带取自游戏内建筑屋面边缘。空中连廊未开放步行。
- 本部二校结合[学校实景地图](https://map.hit.edu.cn/)、[主楼照片](https://map.hit.edu.cn/photos/large/20240314173218.jpg)、[校园航拍](https://arch.hit.edu.cn/2022/1003/c11952a281900/page.htm)和公开地图校对。建筑布局、层高、路宽和植被均为近似值。地图数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)。
- 深圳详见 [SHENZHEN.md](SHENZHEN.md)。[Hittopu](https://github.com/Hittopu/3dgs-campus-training-assets) 提供的实拍序列用于外形校对。没有分发照片或训练高斯模型。
- 深圳周边参考 [Sentinel-2 cloudless 2020](https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2020_3857/default/g/13/3568/6689.jpg)（EOX IT Services GmbH，含修改后的 Copernicus Sentinel 数据）判断植被覆盖。远景取 [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) Terrarium 13 级瓦片 6689/3567、6689/3568，以约 22.590385°N、113.964517°E 为参考，间距 30 米。SRTM data courtesy of the U.S. Geological Survey。已平滑并衔接游戏地面，校内沿用平地，楼底标高未经实测。

## 构建检查

依次运行 py -X utf8 build.py、py -X utf8 pack_single.py、py -X utf8 shenzhen_test.py --offline。威海回归测试用 py -X utf8 campus_test.py。
