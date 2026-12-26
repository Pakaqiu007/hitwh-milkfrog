# 哈工大（威海）独立校园场景 · v2.2.0

解压后将 HITWH-Weihai.glb 导入支持 glTF 2.0 的软件，例如 Blender 的“文件 → 导入 → glTF 2.0”。文件内含贴图，不需要游戏、服务器或账号。约 1.01 GiB，含大量共享网格的节点，请在桌面端导入，先保存工程，再按需隐藏室内、树木和陈设。移动端建议先拆分和简化。

## 内容与坐标

- 高清日常场景，含威海校园建筑外观、已建室内、地形、道路、海岸、植被、停车与街边设施。未加载哈尔滨本部、玩家、任务或校庆限定布景。场景按原模型名称组织。
- 单位为米，Y 向上，X 向东，负 Z 向北。survey.json 使用游戏平面坐标 [东, 北]，映射到 GLB 为 [东, 高度, -北]。局部原点沿用游戏场景，无测绘精度保证。
- places 为 54 个命名地点的平面轮廓，roads 为道路线，campusWalks 的记录为 [编号, 名称, 宽度, 折线]。blocks 为游戏的阻挡多边形，fixtures 为 [类型, 东, 北, 逆时针弧度, 宽度, 深度]。它们用于辅助定位和搭建碰撞，不含完整物理、室内导航和树干逻辑。
- 这是静态快照。动画、电梯、交互、动态光影、水面反射与自定义着色器需在目标引擎另行设置。材质转为标准 PBR，外观与游戏可能不同。游戏内建模参考不同时期的影像，保留了当前游戏的新增内容。
- 从完整源码包重新生成可用 Python 和本机 Chrome。安装 Python 的 playwright 包后，依次运行 python build.py、python export_map.py 和 python campus_test.py --survey，输出在 dist 目录。

## 署名和使用

游戏与导出工具见 https://github.com/Pakaqiu007/hitwh-milkfrog 。基础场景来自 https://github.com/zimingz2004/hitwh-campus-film 。地图数据 © OpenStreetMap contributors，https://www.openstreetmap.org/copyright 。渲染使用 Three.js。外观参考 https://hitwh.roger-niu.com/ 和百度全景。本包不附全景照片。

Contains modified Copernicus DEM data (2021). © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018 provided under COPERNICUS by the European Union and ESA. All rights reserved.

分享本文件供查看、导入和研究。请保留来源和署名，第三方素材、数据和标志仍受原权利条款约束。此包未另行授予第三方素材的商用或再分发许可。
