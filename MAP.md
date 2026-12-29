# 哈工大（威海）独立校园模型 · v2.10.0

解压后，在 Blender 选择“文件 → 导入 → glTF 2.0”，打开 HITWH-Weihai.glb。贴图已内嵌，无需游戏、服务器或账号。模型约 1.33 GiB，有 15.9 万个网格节点。建议使用内存充足的桌面设备，导入后先保存，再按需隐藏室内、植被和陈设。

若全景中建筑很小，请在大纲中查找“主楼”或“室内”，选中一个网格后按小键盘句点聚焦。海面和远山占据了大部分场景范围。

## 覆盖范围

- 威海高清日常场景，含建筑、已建室内、山地、黄海海面、道路、水体、植被、停车和街边设施。保留 95 个室内分组中的已建内容，并展开按楼层加载的陈设。分组数不等于完整建筑数量，部分楼层、房间和家具来自估绘。
- 只采集威海场景，不含跨校连接、其他校区模型、玩家、NPC、机甲、任务、校庆限定布景或游戏程序。停车位上的静态车辆属于场景陈设。
- 这是静态快照。电梯、门、季节布景、动态灯光、反射、水面着色和交互不会运行。材质按标准 PBR 近似转换，局部色彩和透明效果可能与游戏有差异。
- 202 个顶层分组，16,687 个网格，479 个材质，282 张内嵌 PNG。计入重复放置的实例后，共 49,895,966 个三角形。包含远景的世界轴对齐包围盒约为东西 14,000 米、南北 7,443 米、高差 270 米。该范围包含黄海和远山，不能用来估算校园用地面积。

## 坐标与定位

单位为米，Y 向上，X 向东，负 Z 向北。survey.json 的平面点为 [东, 北]，换到 GLB 为 [东, 高度, -北]。主楼附近是局部坐标原点。不同年代的影像和估绘混用，坐标不具备测绘精度。

| 字段 | 数量 | 内容 |
| --- | ---: | --- |
| places | 54 | 地名与平面轮廓 |
| roads | 372 | 道路折线，包含部分步道 |
| campusWalks | 91 | [编号, 名称, 宽度, 折线] |
| blocks | 2,437 | 辅助定位用阻挡多边形 |
| fixtures | 503 | [类型, 东, 北, 逆时针弧度, 宽度, 深度] |

道路和阻挡多边形按原场景南侧边界裁至北坐标 −435 米。定位数据不含完整碰撞、树干、楼层导航或物理参数。

## 校验与复建

下载包内只有模型、定位数据和本说明。解压后可用 PowerShell 的 `Get-FileHash .\HITWH-Weihai.glb -Algorithm SHA256` 核对模型。

- HITWH-Weihai.glb 的 SHA256 为 `6349646f5630ee3926f2e28eddeca84689b6a8248a9d7ed8c74833a10b2953c2`。
- survey.json 的 SHA256 为 `e0e630195beada29da6173e6fa18ec7cbe2b123daf5597835dc8efc933836863`。

如需从 v2.10.0 网页包重新生成，将仓库中的 export_map.py、export_map.js、weihai_snapshot.js、clip_survey.py 和 verify_map.py 放在同一目录。安装 Python 3.11 或更新版本和本机 Chrome，再依次运行下列命令。复验脚本读取所有几何和内嵌图片，输出 validation.json。浏览器字体与绘制差异可能改变贴图字节。

```sh
python -m pip install playwright numpy pillow
python export_map.py --web dist/web.zip --out dist/map
python verify_map.py dist/map
```

## 署名和使用

游戏与导出工具见 https://github.com/Pakaqiu007/hitwh-milkfrog 。基础场景来自 https://github.com/zimingz2004/hitwh-campus-film 。地图数据 © OpenStreetMap contributors，https://www.openstreetmap.org/copyright 。渲染使用 Three.js。外观参考 https://hitwh.roger-niu.com/ 和百度全景。本包不附全景照片。

Contains modified Copernicus DEM data (2021). © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018 provided under COPERNICUS by the European Union and ESA. All rights reserved.

分享本文件供查看、导入和研究。请保留来源和署名，第三方素材、数据和标志仍受原权利条款约束。此包未另行授予第三方素材的商用或再分发许可。
