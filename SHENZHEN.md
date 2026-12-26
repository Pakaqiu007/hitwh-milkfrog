# 奶蛙出发 · 深圳校区

用 Chrome 或 Edge 打开 dist/HIT-Three-Campuses.html。进入自由探索后按 M，选深圳。大学城入口可沿路到 T6 楼外，右转绕过楼角后进入主楼广场。威海南门外沿东西向道路可前往深圳，哈尔滨本部在道路对面。

## 依据和范围

- [校方校园地图](https://www.hitsz.edu.cn/33/list.htm) 提供组团位置、楼名、道路、河岸与北向关系。按图估算占地，游戏内跨校连接和周边坡地经过改编。
- [IEC 项目摄影](https://www.iecwww.com/en/cases/article/2002) 用于高层竖向格栅、教学楼水平窗带、架空连廊和入口剪影设计。楼高、门窗、立面分格及植被为近似值。
- [校方荔园报道](https://www.hitsz.edu.cn/news/2019/1122/c14a11616/page.htm) 与[文化浸润廊报道](https://www.hitsz.edu.cn/news/2020/0720/c6a9608/page.htm) 用于定位凉亭和 4、5 栋连廊。
- [Hittopu 手机拍摄序列](https://github.com/Hittopu/3dgs-campus-training-assets) 抽查了主楼和火箭共 22 张可读照片，观察台阶、柱脚、窗棂和雕塑细部。项目提供训练照片和脚本，未附可直接使用的三维模型。游戏使用手工参数化几何，不分发照片、脚本或训练产物。
- [校方火箭揭牌实拍](https://www.hitsz.edu.cn/news/2023/0919/c6a10486/page.htm) 的正面、俯拍与侧面照片用于确定主楼七开间退台、尖顶、柱廊、草坪与展品的关系。火箭箭体按报道高 10 米、直径 0.6 米建模，其余尺寸和定位为视觉估算。
- [校区总务处](https://ssd.hitsz.edu.cn/)链接的[春华路百度全景](https://map.baidu.com/#panoid=01005700001312021435358305Q&panotype=street&heading=236.46&pitch=-2.77) 此次可加载，参考红砖铺装、旗杆、花池和白色立面。A 楼约 32 米的通廊参考[大学城早期报道](https://news.sina.com.cn/c/2003-08-18/0828585692s.shtml)。模型没有嵌入参考照片或全景素材。
- 当前可探索室外，楼内房间、公共区域室内和全校实测标高未制作。大学城其他院校未建模。

## 维护

src/shenzhen.js 中的 u、v 为参考图裁切后的平面坐标。X、Y 将其转换为游戏坐标，立面和碰撞共用同一局部坐标系。保留原始威海数据，组合地图在加载时裁掉威海东侧可玩边界之外的背景。单独导出威海仍走原导出路径。

在项目根目录按顺序运行以下命令。测试需要 Python Playwright 及本机 Chrome。

```
py -X utf8 build.py
py -X utf8 pack_single.py
py -X utf8 shenzhen_test.py --offline
py -X utf8 campus_test.py
```

深圳测试逐点查询直达位置及碰撞体中心，沿威海南门至深圳主楼调用导航步进，检查四个地图页签、深圳 11 个和本部二校 12 个按钮的实际落点，并输出截图。测试没有覆盖所有驾驶速度、飞行和多人玩法。

## 本地程序化模型接入

在 [liwenyu2002/hit-campus-3d 的深圳源码](https://github.com/liwenyu2002/hit-campus-3d/tree/2da67c7b49e282e741d3d5d31a19d1024b076121/src/regions/sz) 基础上，适配了 abc、cde、fg、research、lab、dorm、canteen、design 中的建筑。包含旧教学区、信息楼、风洞、活动中心、实训楼、荔园公寓、食堂和国际设计学院教学区。保留原有 H 主楼照片重建、教学区 T 楼、游戏路网及传送点。

各组团按原有地图分别配准。游戏合批绘制墙体、窗格、梁柱和标识，保留专用网格和地面碰撞。教学楼、礼堂和餐厅含局部推测性布置，楼上及阶梯未实现完整分层导航。未核实上游代码及数据的再分发授权，本版仅供本地使用。
