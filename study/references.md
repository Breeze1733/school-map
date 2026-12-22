# 大学城校区实景核对记录

校园坐标以米为单位，X 向东，Y 向北，Z 向上。文雍广场中心的平面坐标为 (0, 0)。坐标转换沿用仓库的近似 WGS84 原点。以下按资料能支持的精度建模，照片没有相机标定，不能直接量取绝对尺寸。

## 依据与取舍

| 范围 | 核对资料 | 本次采用的依据和仍需校准的项目 |
| --- | --- | --- |
| 校园范围 | [管委会校区介绍](https://www2.scut.edu.cn/scutnxq/8511/list.htm)、[2023 年研究生宿舍建设公示图](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf) | 管委会列出占地 97.63 万平方米，公示用地 976301.86 平方米。公示图注明建筑外轮廓及园林布置仅作示意，不能用此面积验证每栋楼的精度。 |
| 路网与施工 | [校区地图](https://www2.scut.edu.cn/scutnxq/8558/list.htm)、[新生通关指南](https://www.thepaper.cn/newsDetail_forward_34022634)、[在建项目公告](https://www2.scut.edu.cn/scutnxq/2022/0111/c8564a457725/page.htm) | 甲工路与文雍路交汇处采用航拍可见的三角绿岛、转弯支路和三处过街线。路宽和切点为估计值。临时围蔽、在建楼层及交付情况可能变化。 |
| 琴湖与韵湖 | [学校校园风光](https://www.scut.edu.cn/new/9284/list.htm)、[管委会实景](https://www2.scut.edu.cn/scutnxq/8512/list.htm)、下方教学区航拍和阶梯瀑布 | 采用底图标为实测的西岸线。校区地图中较早的直角铺地与现场曲岸不同，优先用实测线和照片。岛桥折点按导览图估计，护栏及结构高度未实测。阶梯瀑布采用静态堰面。 |
| 仁厚里 | [美育基地建筑说明](https://www2.scut.edu.cn/scutnxq/rhlmyjd_35857/list.htm)、下方祠堂航拍 | 保留两祠五宅的七个图上轮廓，对应雅乐黄公祠、应麟黄公祠，补入八角亭、休闲空间和铺地。亭高、柱距、玻璃分格、民居立面和屋顶细节为照片估计，未建内部布局。 |
| 山地 | 2023 年公示图的山体线、校区导览图、音乐厅草坡实拍 | 采用四组共 22 条等高线，缺少高程注记，暂取 1 米等高距，按相邻线距离插值。山顶高度为相对估计。新建筑、桥头和道路附近收坡，避免地形遮挡设施。 |
| 教学与体育 | 2022 年教学区南北轴线航拍、游泳池实拍、[华工图书馆概况](https://www.lib.scut.edu.cn/bggk_40990/list.htm) | A1 至 A4 屋顶光伏按可见成排分布布置，数量及倾角估计。游泳池西看台取图线位置，桁架、扶梯按外观比例建模。 |
| 生活区与建筑外观 | [宿舍图文](https://www.sohu.com/a/335445885_256930)、[研究生宿舍竣工资料](https://www.gcpo.com.cn/gcpo/c100027/202605/09e93b9448424a38bfae1d9233215344.shtml)、[B11 实验室](https://ugainian.com/news/n-8512.html) | 以竣工航拍核对 E 区外廊和庭院，其他宿舍的窗格和出入口尚未逐一复测。 |
| E1 至 E3 | [E 区北立面](https://www.gcpo.com.cn/gcpo/c100027/202605/09e93b9448424a38bfae1d9233215344/images/780d99d38ce6460ab9bbdf517eba40d6.png)、[下沉庭院与门廊](https://www.gcpo.com.cn/gcpo/c100027/202605/09e93b9448424a38bfae1d9233215344/images/8556aa9db57a4acfb0ad07e87b5624db.png)、[内廊](https://www.gcpo.com.cn/gcpo/c100027/202605/09e93b9448424a38bfae1d9233215344/images/644150b6915549dface4959d44b4cef1.png) | 按图上楼层与两侧屋面的相对高差建模。E1 北侧的高度文字压到图框，按南侧 44.4 米减去一层 3.6 米推算。E2、E3 北侧取 44.4 米。台地相对高 2.92 米及阶数为估计。 |
| B12、B13、A5、第二冷站 | 规划公示图、[校区周边影像](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) | B12 南侧菱形广场与 B13 东侧交叉铺地按图线定位，材料与局部铺装边界为估计。A5 以 53.75 米为屋顶控制高度。第二冷站按 5L-059 的四层标注重建，屋顶设备排布、数量和机房尺寸为示意。 |
| 体育场和室外球场 | [暑期场馆安排](https://www2.scut.edu.cn/scutnxq/2026/0720/c8564a632777/page.htm)、公示图、Esri World Imagery、新生指南 | 分开建模两条环道及直道加长段。北场图线未逐道标注，分道数按场地宽度估计。教学区体育场有维修改造计划，尚缺竣工测量。C6 南侧三块排球场按图上线位布置。西三门附近旧图为三块篮球场，影像可见六块横向蓝色小场地，暂按羽毛球场表现。 |
| 体育馆、泳池与酒店 | [大学城游泳馆通知](https://www2.scut.edu.cn/scutnxq/2026/0507/c8564a626204/page.htm)、下方泳池实拍、Esri World Imagery | 体育馆四面采光带跟随曲面。东池按地面实拍保持露天，西池亮色覆盖面按分段棚顶重建。网球场仅为东北两片加棚。中心酒店西侧一对球场和水池依据影像相对位置布置。遮盖是否常设、材质、净高和池宽仍待核准。 |
| 商店、取件点和学习空间 | 新生通关指南、[校区物业服务指引](https://www2.scut.edu.cn/scutnxq/xqwyfwyz/list.htm) | 一饭对面超市按三层、砖墙、格栅和竖向店招建模。仁厚里休闲空间补临湖店招与室外桌椅。打印、快递、尚学空间及物业服务仅用于辨认楼栋。 |

### 校道纵坡与建筑基底

[生活区逐栋核对记录](residences.md)列出 C1 至 C17、D1 至 D5 的参照路和资料空白。生活区新增 197 个同批点用于局部校正，另用 82 个 2022 年的点复核外围坡向。

[全校基础采样表](../source/road-levels.json)记录 229 个百度地图全景点，每行依次为全景编号、校园 X、校园 Y 和原始 Z。由街景平面坐标反算校园坐标，取至 0.1 米。仅使用 2013 年 12 月 22 日、设备高度 2.14 米的同批记录。排除了东侧外环路上与校内环路分属不同道路的孤立高点 (266.2, 384.1)，也没有混用后续批次中重复的固定高度。Z 的绝对基准未核实，表中只比较同批点之间的差值。

| 沿路方向 | 街景记录的 Z 变化 | 模型中对应点的地面变化 |
| --- | --- | --- |
| 生活区环路，从[一饭段](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221522355675D&pc=1)经 [C8 段](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221523045905D&pc=1)到[二饭段](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221523486225D&pc=1) | 先降 1.86，再降 3.06 米 | 先降 1.85，再降 3.10 米 |
| 教学区环路东侧，从[南侧弯道](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221325026655D&pc=1)经[低点](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221325326505D&pc=1)向[北](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221325556635D&pc=1) | 先降 1.47，再升 2.74 米 | 先降 1.53，再升 2.76 米 |
| 教学区环路西侧，从[体育馆南侧路口附近](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221349499715D&pc=1)向 [A4 西侧弯道](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221348531385D&pc=1) | 下降 2.69 米 | 下降 2.73 米 |

实景可查看[一饭段](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522355675D&pos=0_0&z=1&from=PC)、[C8 段](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221523045905D&pos=0_0&z=1&from=PC)和[教学区东侧低点](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221325326505D&pos=0_0&z=1&from=PC)。以上数值取自道路上的点，不能直接当作两栋楼首层之间的实测高差。

`grades.py` 用薄板样条拟合道路起伏，统一抬高 0.5 米以容纳负值，再生成间距 2 米的地形网格。沿 43 条车行线约每米重采样，平滑纵断面，按距中心线的距离衰减横向修正，路口将相交的断面加权。缺少入口近照的楼基按楼体上部轮廓，参考临近校道和楼栋中心的估计高度。一饭、商铺和 E1 等采用已有入口约束。楼顶和上层墙面按楼栋统一抬升。门前台阶、路缘和已有山体保留局部高差。楼基、支路、道路横坡及新建区的标高属于推算。

运行 `python study/gradecheck.py` 可复核道路和入口，并在基础采样表内逐点留出一个样本，使用其余点预测该处原始 Z。绝对误差中位数约 0.08 米，90 分位约 0.58 米，最大约 2.71 米。这个检查只反映同批记录内部的一致性，无法验证 2013 年之后的道路改造或建筑室内地坪。

### C 区宿舍地势与 C8、C9 楼下通道

现场反馈确认 C8 和 C9 中部各有楼下通道。下面把能从影像看见的路段、图纸尺寸和模型推算的高差分开记录。

- [2023 年航拍约 00:42 至 00:48](https://www.bilibili.com/video/BV1uF411D7N9/?t=42)和 [2025 年航拍约 01:00 至 01:15](https://www.bilibili.com/video/BV175V8zaE3W/?t=60)的公开预览帧可辨认宿舍中段、球场和两侧支路。Esri Wayback 的 [2022](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/45134/19/227627/427288)、[2024](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/16453/19/227627/427288)、[2026](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/227627/427288) 版影像可见两组球场之间大致南北向的铺装带，年份指底图版本。屋顶和树冠遮住了楼下走向，画面不能证明两端完全直通，也看不出准确坡折位置。
- 百度街景可核对东侧[两栋楼之间的分岔](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221523136055D&pos=1_1&z=3&from=PC)、[C8 北侧路口](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221523121545D&pos=2_3&z=4&from=PC)、[C9 南侧路口](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221523181465D&pos=2_3&z=4&from=PC)和[西三门](https://mapsv0.bdimg.com/?qt=pdata&sid=0900480012221226145100255HR&pos=2_7&z=4&from=PC)。前三处是 2013 年街景，西三门是 2022 年。球场边的低绿篱按图元 56741 至 56809 之间的成对边线分段，通道两侧绿带参考 56738、56748，植被尺寸为估计。
- [规划总图](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf)中，C8 两端取 57084、57089 和 57334、57332，C9 取 57355、57354 和 57113、57109。对应的图上间距约为 5.05、5.16 米，两组中点相差约 0.52 米，C9 偏西。模型以各自的中点对齐楼下开口，楼间未显示的边线做线性插值。57070、57234 只限制延伸铺装范围。55279、55278 的间距约 6.42 米，用来估计结构跨度。以上均未通过竣工测量验证。[架空层照片](https://5b0988e595225.cdn.sohucs.com/q_70,c_zoom,w_640/images/20190822/ed08c945a33c4965b6941c594245a366.jpeg)只作材质参考。
- C8 北侧、C9 南侧的弯道按 49391 至 49397 的中心线重新取点。直段路宽按 49379 和 49292、49294 两侧边线间距约 5.96 米取值。地形连续穿过两栋楼，C8 西侧楼梯的水平台面不再拉低通道西缘。铺装与两条弯道共用半米网格切分接缝。

C8、C9 一带补入 20 个同日、同设备高度的外侧道路采样点。下表按南到北排列，距离为相邻点间的平面距离之和。两组样本都在外围，不能直接量出宿舍首层标高。

| 路段 | 同批街景 Z 变化 | 平均纵坡 | 模型地面变化 |
| --- | --- | --- | --- |
| 东侧生活区环路，[南端](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221523031205D&pc=1)到[北端](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221523270625D&pc=1)，17 点约 114.3 米 | 下降 1.79 米 | −1.57% | 下降 1.79 米 |
| 西侧外环，[南端](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221210416335D&pc=1)到[北端](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221210545795D&pc=1)，10 点约 104.9 米 | 下降 3.04 米 | −2.90% | 下降 3.01 米 |

**通道与内街均为插值估计。** 模型沿每栋中段南北外墙间约 10.09 米的铺装中线，C8 向北下降约 0.26 米，C9 向北下降约 0.28 米。两条支路从西往东总体升高，取校园 X 为 −516 至 −425 米的直段，C8 北侧约升 1.52 米，C9 南侧约升 1.78 米。未找到能从南口连续拍到北口、同时可标定高差的近景，室内坡度、净高和具体收口仍需现场核实。运行 `python study/gradecheck.py` 可检查导出网格、通道净空、横坡、坡脚及弯道路面接缝。

### C10 到 C12 的地势变化

现场反馈确认 C10 的地势高于 C12。将楼间坡道和东西向校道分开校准，避免把校道两点的差值直接套给楼基。

- **东西向校道。** 在[原始采样表](../source/road-levels.json)补入同批 25 点。取 [C10 北侧](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221527241325D&pc=1)至 [C12 南侧](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221528056315D&pc=1)两点，向西约 158 米，Z 从 3.16 降到 0.65，平均下降约 1.6%。其中 [C10 西端附近](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221527400045D&pc=1)到[下一个路口](https://mapsv0.bdimg.com/?qt=sdata&sid=01004800001312221527496215D&pc=1)约 36 米下降 0.70 米，继续往西到 C12 南侧的一段校道，X 从 −562.5 到 −582.8 米只下降 0.09 米。按校道方向投影采样点，分段插值后平滑接入两侧地面。模型在上述三个区间分别下降约 2.51、0.70 和 0.10 米。
- **C10 与 C11 之间。** 2013 年 12 月 22 日的[坡口街景](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221527428495D&pos=1_2&z=3&from=PC)、[正面上半幅](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221527442265D&pos=1_4&z=4&from=PC)、[正面下半幅](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221527442265D&pos=2_4&z=4&from=PC)、[相邻机位](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221527456665D&pos=2_3&z=4&from=PC)可见，从校道往南看，左侧靠 C10 是连续上坡路，右侧靠 C11 是分两跑的宽台阶，中间有斜坡花池。[2026 版卫星底图](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/227625/427288)能定位两楼间的铺装及绿化，树冠挡住了部分细节。坡道直段参考[总图](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf)人行路边线 57156 和 57160，图上相距约 5.96 米。上端按 57323、57157、57399 和 57214 的转角接入 C10 一侧，南缘参考 57203、57204 的弧线。
- **估算范围。** 根据相邻视角可见的踏步边缘，下段暂按 13 级、上段按 12 级。上段有行人遮挡，级数有误差。用相邻机位约 5.9 米的横向间距和楼梯两侧在全景中的方位粗估梯段进深及升高，模型每级取 0.144 米，总升高约 3.6 米。并行坡道按约 44 米渐升，楼翼、庭院和绿化带随坡衔接。楼前高差、坡折、坡长及楼基均缺竣工标高，不能把 3.6 米与 2.51 米相加作为两栋楼的实测落差。
- `study/gradecheck.py` 同时检查两侧路面、C10 和 C12 楼基的高低顺序、整条坡道的纵坡、分段踏步及两端接地情况。

### 从校道路面到首层入口

**近期现场画面**

- [校方环校跑图文](https://www2.scut.edu.cn/scutnxq/2026/0106/c8563a616867/page.htm)于 2026 年 1 月发布。[南门附近](https://www2.scut.edu.cn/_upload/article/images/34/f3/a41572f0474e8933cfe0df8abd63/19d5f4e0-480a-415c-9222-309afa1e8f32.jpg)能看到低矮长阶，[B1 路侧](https://www2.scut.edu.cn/_upload/article/images/34/f3/a41572f0474e8933cfe0df8abd63/b5c1208c-ea9e-4241-b2ca-c130bc1bbd0a.jpg)能看到缘石和铺地。两张照片无法量出连续路段的纵坡。
- 2024 年 6 月发布的[校园骑行画面](https://www.bilibili.com/video/BV1BM4m1S7DA/?t=25)约 00:25 至 00:40 可见一饭深色前阶和分隔花池，保留原模型五级的估算。[约 09:40 至 10:05](https://www.bilibili.com/video/BV1BM4m1S7DA/?t=580)可见环境学院一侧的浅阶和红砖门廊。
- 2025 年 1 月发布的[校园介绍](https://www.bilibili.com/video/BV1MAwheFEhG/?t=200)约 03:20 至 03:40 可见中轴另一侧的门厅、砖柱和横向浅阶。两侧门厅暂按三级、每级 0.13 米建模。其后的通道画面缺少定位参照，未把两侧斜坡套到所有楼门。
- 视频依据为公开预览帧，时间取近似值。发布日期不能代替拍摄日期。照片和视频的透视、遮挡与镜头俯仰都会影响估读。

**教学区西侧校道**

近期影像没有完整覆盖五处梯口，以下用 2019 年 10 月 9 日的百度全景近照辨读。表中高差仅从底部铺地算至最高踏步。模型另给梯前铺地相对道路基准 0.16 米。每级高度、坡道坡比、扶手和花池宽度均为估算。

| 近照 | 可辨特征 | 模型级数与净升高 |
| --- | --- | --- |
| [A1 西门](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124101772P&pos=4_15&z=5&from=PC) · [相邻画幅](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124101772P&pos=4_0&z=5&from=PC) | 主梯比另两处短，分隔花池有细干植物 | 约 10 级，1.40 米 |
| [A2 西门](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124217992P&pos=4_15&z=5&from=PC) · [相邻画幅](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124217992P&pos=4_0&z=5&from=PC) | 主梯与两侧窄梯之间有连续绿篱，可见梯脚排水沟 | 约 15 级，1.95 米 |
| [A3 西门](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124347522P&pos=4_15&z=5&from=PC) · [相邻画幅](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124347522P&pos=4_0&z=5&from=PC) | 梯边深色收边，花池间有细干植物 | 约 15 级，1.95 米 |
| [体育馆东侧](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124223882P&pos=4_7&z=5&from=PC) · [相邻画幅](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124223882P&pos=4_8&z=5&from=PC) | 从路侧升向前坪，北边有折返坡和金属护栏 | 约 11 至 12 级，取 12 级，1.68 米 |
| [泳池配楼东侧](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124395072P&pos=4_7&z=5&from=PC) · [相邻画幅](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124395072P&pos=4_8&z=5&from=PC) | 门前从路边上行，南侧为沿墙坡道 | 约 11 至 12 级，取 12 级，1.68 米 |

[规划总图](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf)提供水平位置。教学楼对应图元 34521 至 34612，体育馆对应 43628 至 43633、45594 至 45606，泳池对应 48354、48412 至 48420 和 48614。图例中的车库出入口符号不能当作路面高程。A1 对面仅能确认绿坡，未添加对称楼梯。

在 `entrances.py` 中分别确定梯脚和上沿。五处梯脚与各自最近的校道断面关联，同一入口共用相对基准，避免倾斜地面扭曲单级踏步。A3 东北角和 A4 台地间的空地按两端约束插值。检查仅验证几何衔接，未据此认定有实测精度。

### 南北天桥和中环东路

[管委会教学区全景原图](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/518c310e-0297-4a5f-be1b-ee18eff83314.png)左下可以看到南桥、桥下道路和体育馆旁的落地点。[校方交通安全提示的附图](https://www2.scut.edu.cn/scutnxq/2025/1006/c8564a604296/page.htm)帮助辨认两侧校道、网球场和饭堂。桥缘和梯道还参照了[广州市规划公示图](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf)。图纸和实景走向有冲突时，优先采用多期影像中稳定可见的轮廓。

下表链接到 Esri World Imagery Wayback 的局部影像。拍摄日期取自 30 cm 图层的 SRC_DATE 字段。影像发布日、卫星拍摄日和施工完成日各有不同。源影像只用于核对，没有打包进地图。

| 拍摄日 | 南桥 | 北桥 | 核对内容 |
| --- | --- | --- | --- |
| [2022-10-21](https://www.arcgis.com/home/item.html?id=356472a9dc3942a28c6c0ad2294d0751) | [桥跨与校道](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/16453/19/227630/427291) | [桥面](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/16453/19/227625/427292)、[球场侧](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/16453/19/227625/427291) | 南桥两侧支路上的过街线。北桥外露的红色桥面及靠篮球场一侧的直段。 |
| [2025-03-25](https://www.arcgis.com/home/item.html?id=b98f2696e07a47f19695e3c57eded357) | [生活区](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/227630/427290)、[体育馆侧](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/227631/427292) | [二饭侧](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/227625/427291)、[跨路顶棚](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/227625/427292)、[东侧引道](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/227626/427293) | 南桥弧形长棚与两侧铺地。北桥有深色顶棚，露天引道呈浅灰色，东端向网球场北侧弯入。 |

#### 近地照片和取舍

下表链接到百度地图街景的局部画面。时间按全景记录的拍摄日填写。可用同一拍摄点的其他角度核对桥头与周围建筑的相对位置。仓库中只保留链接。

| 拍摄日 | 视角 | 能确认的细节 |
| --- | --- | --- |
| 2022-12-26 | [北桥全跨](https://mapsv0.bdimg.com/?qt=pdata&sid=0900480012221226110648872HR&pos=0_0&z=2&from=PC) · [另一侧车道的梁底](https://mapsv0.bdimg.com/?qt=pdata&sid=0900480012221226095046111HR&pos=0_1&z=2&from=PC) · [排水弯管近景](https://mapsv0.bdimg.com/?qt=pdata&sid=0900480012221226095046111HR&pos=1_7&z=4&from=PC) | 圆形双柱、横梁、浅色竖杆栏杆、沿梁外缘的白管及绕梁下接的弯头。车道一侧有白色矮隔栏，另一侧有绿色围栏。拍摄时桥面还没加顶棚，模型保留 2025 年影像中的顶棚。 |
| 2013-12-22 | [二饭南立面](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221523542895D&pos=0_1&z=2&from=PC) · [门前校道及支路](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221523528895D&pos=0_0&z=2&from=PC) | 可见玻璃转角、楼外梯、砖铺广场和丁字路口支路上的过街线。拍摄时北桥尚未建成。楼外梯和北桥下桥梯道是两处不同设施。 |
| 2019-10-09 | [网球场一侧的校道弯道](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091124521402P&pos=0_0&z=2&from=PC) | 校道过街线、路缘、步道与绿坡的位置关系。引道接入的具体曲线结合[较新的东侧影像](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/227626/427294)估计。 |
| 2013-12-22 | [南桥生活区梯脚](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522305855D&pos=0_0&z=2&from=PC) · [侧面分段及平台](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522261015D&pos=1_4&z=4&from=PC) · [体育馆口](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221320336915D&pos=0_1&z=2&from=PC) | 生活区侧分段上行，梯段在棚外，桥下有修剪灌木。体育馆侧为坡道，能看到高低错开的两片棚面。 |
| 2022-12-26 | [南桥桥下](https://mapsv0.bdimg.com/?qt=pdata&sid=0900480012221226095015001HR&pos=0_1&z=2&from=PC) | 弧形桥腹、柱墩和支路出入口的相对位置。 |

#### 南天桥两端

- **体育馆侧**　[入口正面](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221320336915D&pos=1_4&z=4&from=PC)和[另一侧的入口花池](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221320366715D&pos=2_3&z=4&from=PC)可见向上延伸的坡面、两片高低错开的顶棚、三角形钢架和低花池。模型沿用图元 61947 至 61950 的桥缘控制点。按两期俯视图沿弧线粗估棚长约 126 米，西端梯道露天。
- **生活区 D4 侧**　2013 年 12 月 22 日的相邻街景中，[主梯上半幅](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522320895D&pos=1_2&z=4&from=PC)和[同一机位下半幅](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522320895D&pos=2_2&z=4&from=PC)可拼读出两段主梯、坡面平整的灰色中央推车道和侧边网栏。[侧向短阶近景](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522290945D&pos=2_3&z=4&from=PC)可辨认出面向校道的三级踏步。[旁边的铺地](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522305855D&pos=2_3&z=4&from=PC)沿前进方向顺坡接人行道。画面里的临时围挡、海报和展位没有建入模型。
- **复核梯级**　放大同一天的[上半图](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522320895D&pos=3_5&z=5&from=PC)和[下半图](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522320895D&pos=4_5&z=5&from=PC)，沿中央灰坡右侧看浅色踏步前缘，再用[相邻机位](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522305855D&pos=4_5&z=5&from=PC)核对。下段约 17 道边缘，上段被树挡住。模型沿用上下各 17 级、坡宽 1.05 米、梯脚高出人行道 0.45 米的估值。上段级数和总级数待核实。
- **路面衔接**　[三级侧阶正面](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522290945D&pos=4_7&z=5&from=PC)可见小方砖包边。[D4 方向](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221522340705D&pos=4_5&z=5&from=PC)的铺装缓降至人行道。[体育馆口左半幅](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221320336915D&pos=4_8&z=5&from=PC)及[右半幅](https://mapsv0.bdimg.com/?qt=pdata&sid=01004800001312221320336915D&pos=4_9&z=5&from=PC)可见浅色方砖、一道横缝和两侧低花池。已去掉统一套用的成排篦子、矮柱和多道横条。铺砖尺寸、坡长与转向幅度仍是估计。上述街景拍摄于 2013 年，未找到能逐级复核现状的南桥新视频。

#### 北天桥建成后的画面

北桥按中环东路、篮球场北边线和网球场北边线定位。图元 58462 至 58485 记录了早期折梯与棚缘。近期俯视影像显示东侧弯坡接网球场北侧，西侧梯道沿篮球场落地。过街线在丁字路口的支路上。

下表按发布日期排列。核对了公开的原始封面和 480 × 270 视频预览帧，预览间隔约 5 秒。未取得连续原片。发布时间与拍摄时间可能相差几年，优先按有无顶棚区分施工阶段。

| 发布日期 | 视频和时间 | 画面可见内容 |
| --- | --- | --- |
| 2021-12-13 | [《华工大学城二食堂天桥完工啦》00:00 至 00:31](https://www.bilibili.com/video/BV1Pg411w7fX/?t=0) · [00:52 至 01:38](https://www.bilibili.com/video/BV1Pg411w7fX/?t=52) | 从二饭侧的红黄折线砖路上梯，左右踏步夹着连续宽坡。另一头接灰色路面，沿树池和矮墙通向校道。后半段的临时隔离设施不建入地图。 |
| 2021-12-20 | [《华工二饭天桥营业，冲！！》约 00:15 至 00:40](https://www.bilibili.com/video/BV1AR4y1W75i/?t=15) | 开通初期尚无顶棚。东侧是上行坡面。约 00:40 从桥顶望向西梯，左侧栏杆底部的亮带沿下降方向两次转平，右侧也能见到相应折点。 |
| 2024-11-01 | [《飞瞰华南理工大学（大学城校区）》约 03:07 至 03:30](https://www.bilibili.com/video/BV1A7SoYaE9J/?t=187) | 从篮球场侧接近西梯，画面左侧是二饭，右侧是球场。梯道沿球场边线直下，球场与梯道之间有深绿色高围网，梯脚与饭堂之间是地面铺装。随后镜头进入桥棚，能看到白色分叉支撑、屋脊与两侧的采光带。 |
| 2025-01-21 | [《【华南理工大学】大学城校区有多大？学姐带你逛校园了！》约 05:05 至 05:25](https://www.bilibili.com/video/BV1MAwheFEhG/?t=305) | 字幕点明“二饭天桥”。从梯脚朝上拍到中央平整的宽推车坡，左右是踏步。推车坡中间看不到隔栏或凸起的纵梁，两边的栏杆沿梯段折转。 |
| 2025-05-07 | [《【广州大学城】华南理工大学航拍》01:40 至 02:00](https://www.bilibili.com/video/BV175V8zaE3W/?t=100) · [原始封面 1920 × 1080](https://i0.hdslb.com/bfs/archive/3bdf5c9fc7977791e274f69a35facc6bfb5e9a82.jpg) | 画面拍于加棚前。原图能同时定位篮球场、梯脚、两处梯间平段和灰色梯道与红色桥面的分界。东侧能看到坡面向网球场北边弯入。 |

**西端走向**　从教学区往生活区走，西梯沿桥身方向直下。梯脚正前方就是[二饭门前广场](https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/12718/19/227625/427290)，下桥后可以沿原方向继续直行。二饭楼外自带的楼梯与桥梯独立。旧图元 58462 至 58485 和卫星图上的深色矩形不能证明两者在二层相连。已移除此前误建的高架支路、短梯、门和棚柱，桥侧栏杆连续。

**桥面雨棚和球场围网**　2024 年和 2025 年的画面都能看到左右分叉的白色支撑和连续采光带。柱距、支撑角度和屋脊高度按画面比例估算，采光带材质未核实。航拍中，红色球场边缘延伸至围网，围网与梯脚之间为铺地。沿二饭侧有一排树池。模型据此收窄围网与梯道的间距，补齐硬地和树池。围网高度暂取 4.8 米，间距、树位和树种未实测。

**梯段与级数**　[开通时俯拍](https://www.bilibili.com/video/BV1AR4y1W75i/?t=40)、[逐段上梯](https://www.bilibili.com/video/BV1Pg411w7fX/?t=10)和[加棚后仰拍](https://www.bilibili.com/video/BV1MAwheFEhG/?t=310)共同支持三段直梯，两个短平段均在梯道内。此前按 42 级平均分配的估值偏少。

将上述航拍原始封面下载到仓库外，用 `python study/stair_edges.py /path/to/cover.jpg` 复核。脚本按四角校正透视，避开中央推车坡和外侧栏杆，对两侧踏步的亮暗变化取平均，分段查找暗带。输出只包含数字。原图中每个周期仅约 3 像素，校正不会增加实际细节。

| 从二饭向上 | 下段 | 中段 | 上段 |
| --- | ---: | ---: | ---: |
| 候选暗带数，模型暂取值 | 20 | 19 | 20 |
| 提高对比度门槛后 | 20 | 17 | 20 |

边缘可能受人影、平段接缝和压缩影响。**59 级是模型估值**，尤其是中段，仍需加棚后近景逐级确认。以相邻篮球场的四角和模型中的 15 × 28 米场地作为尺度参照，梯道水平长度约 24 米。保留原梯脚，向桥跨方向调整起梯点，暂取踏步进深 0.36 米，两段平段各 1.38 米。桥头红黄铺砖按早期视频还原观感，花纹间距和覆盖范围为估计。加棚后桥面与东侧坡道按较近影像保留浅灰色。

**宽度与高差**　中央坡道在正面画面中约占梯道总宽的五分之一。按模型总宽 8.4 米，暂取坡宽 1.60 米。模型桥面与梯脚的标高分别为 6.08 米和 0.20 米，落差 5.88 米，均未实测。两期卫星影像标注的源分辨率分别为 0.31 米和 0.5 米，平面精度字段分别为 5 米和 8.47 米。

`study/walkcheck.py` 检查导出模型中两桥每段踏步的层数、推车坡的分段和宽度、南桥顺坡铺地及路侧短阶、北桥沿左右踏步和中央推车坡直下并继续直行的三条路线、广场至二饭门前的地面通行、四处过街坡口，以及二饭与桥之间有无多余的桥面或桥梁构件。检查导出模型中距路面基准 4.90 米以下的桥梁构件是否侵入车道，仅用于检出建模穿插，不能作为车辆限高依据。

### 跑道与步行检查

两座体育场分别以直段两端的圆心连线定向。下列横向偏差为模型分道线与选取的图纸线段端点之间的最大横向距离，只反映对图结果。跑道翻修、图纸原始误差和地理配准误差均未计入。

| 地点 | 两圆心间距 | 内缘半径 | 加长直道 | 对照图元 | 最大横向偏差 |
| --- | ---: | ---: | --- | --- | ---: |
| 南区田径场 | 84.4 米 | 36.50 米 | 西侧约 115 米 | 44928、45014 | 0.063 米以内 |
| 生活区田径场 | 80.0 米 | 37.92 米 | 东侧约 146 米 | 49233、49231 | 0.080 米以内 |

- E2、E3 中间的两段阶梯共检查三条路线，每条 296 个采样点。模型高度栅格的相邻采样最大高差为 0.30 米。导航栅格宽 0.5 米，单个栅格可能跨过两级台阶。
- E 区挡墙与台地参考 26174、26512、26543、26566 及“SG－0铺装波打线”。B12 广场取 46887 至 46896 的圆形、菱形和分隔线，B13 取“园林铺地”47058 至 47195 范围内的 104 条线。C6 排球场参考 57926、57932、57949。
- [环校跑实拍](https://www2.scut.edu.cn/scutnxq/2026/0106/c8563a616867/page.htm)、[甲工路与文雍路交叉口](https://www2.scut.edu.cn/scutnxq/2025/1006/c8564a604296/page.htm)、[文雍路和尚德路围蔽图](https://www2.scut.edu.cn/scutnxq/2026/1106/c8564a639643/page.htm)、[迎新交通图](https://www2.scut.edu.cn/scutnxq/2026/0902/c8564a634213/page.htm)用于交叉核对道路位置。临时施工和单向管制随公告变化，不作为永久路网。
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) 仅供外观与相对位置核对，项目不包含底图像素。拼接影像各处拍摄日期可能不同，E 区在该图层中仍处于施工期，已优先采用竣工资料。

## 教学主楼与韵湖北岸

[广州市规划和自然资源局公示图](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf)标出 1-20 教学主楼西翼两层、主体六层、塔楼十二层。建筑群的 53.75 米标注用于最高的 A5。立面与楼顶分别参考[南侧航拍](https://upload.wikimedia.org/wikipedia/commons/c/c6/%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%95%99%E5%AD%A6%E5%8C%BA%E5%8D%97%E5%8C%97%E8%BD%B4%E7%BA%BF_20220212.jpg)、[北侧航拍](https://upload.wikimedia.org/wikipedia/commons/3/3a/%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%95%99%E5%AD%A6%E5%8C%BA%E5%85%A8%E6%99%AF_20220313-A.jpg)、[从湖边看 A4](https://upload.wikimedia.org/wikipedia/commons/b/ba/%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BAA4.jpg)及[临湖的塔楼](https://upload.wikimedia.org/wikipedia/commons/9/98/%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BAA%E6%95%99%E5%AD%A6%E6%A5%BC.jpg)。图元编号对应 `source/lines.json`。

- A4 南北墙面取 29999、29997，西翼弧墙沿 30218，内庭取 30001。正面依据航拍划分十二个主要开间，入口居中内凹。屋面两侧机房、光伏、设备及内庭走廊按照片比例建模。A4 与 A5 的楼层之间保留架空连廊，A5 平面取 30397，屋面内圈取 30398。
- 北门外梯分三条通道，踏步和中间平台取 30057 至 30157，其中 457.05 至 458.89 米为平台的南北坐标。南侧入口平台中间的矩形开口取 30165，两侧绿地取 22463 和 22464，侧梯分别取 30331 至 30354、30510 至 30533。P3、P4 的 13 个和 10 个车位按图纸落在广场砖面上，无法确认每个车位的现状。
- [校区管委会的湖岸照片](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/8eb43e75-6558-4c81-86b0-155bbab54a3b.jpg)与南侧航拍都显示韵湖转角有弧形绿篱。北岸沿 35188 定位，转角参考 39640、39641，圆弧半径约 9.5 米是依据实景作的估算。树池取 39427 至 39435，同组外框未重复种树。
- 图纸没有给出广场完整标高。平台与下层地面之间暂取 4.02 米高差，南侧通过缓升铺装衔接校道。踏步高度、绿坡、门窗尺寸、护栏和树形均为近似值。步行检查覆盖南北入口、两段侧梯、平台开口和树池，仅验证模型与步行数据的一致性。

## 图书馆、文雍广场、音乐厅与韵湖

新查到的[华工英文官网大学城校区图集](https://www.scut.edu.cn/en/741/list.htm)同时提供广场正面、音乐厅草坡和湖岸近景。使用[规划公示图](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf)的“建筑标准层”“建筑构架”“WINDOW”“园林堤岸”“园林铺地”图层核对平面位置。对照[校区卫星影像](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)检查两道弧形屋面、采光带和桥面转角。旧照片可帮助辨认长期保留的结构，临时横幅和活动设施未加入模型。

| 位置 | 实景与图纸 | 本轮修改和误差来源 |
| --- | --- | --- |
| 图书馆正门 | [图书馆与广场正面](https://www.scut.edu.cn/_upload/article/images/dd/d8/5cf0a3b94e119cee8f05db0d84ce/b4875d4c-f39a-4fa6-a996-20bdcb830451.jpg)、[中心广场航拍原图](https://upload.wikimedia.org/wikipedia/commons/d/d2/%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E4%B8%AD%E5%BF%83%E5%B9%BF%E5%9C%BA_20220212.jpg)、[入口侧照](https://upload.wikimedia.org/wikipedia/commons/8/86/%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E5%9B%BE%E4%B9%A6%E9%A6%862010Side.jpg) | 采用 36602、63770 和 63772 对应的约 67.5 米立面半径。63846 约 70 至 71 米的曲线位于其后，未将两种轮廓混用。按正面照片区分成对与单扇窄窗，预留两层凹廊、白色立柱、玻璃门和雨棚。窗宽、柱径、入深和雨棚斜撑为估算。 |
| 图书馆采光顶 | 公示图“1-12 图书馆”标注 H=40.1，屋面弧线 36595 至 36602、36793 至 36798、36832 及上述航拍 | 将 40.1 米作为图书馆主体最高控制高度。前后楼顶沿图线布置 125 和 95 段构架，中间以 36857 至 36860 的两组弧线限定采光带。横撑、百叶、各层标高和材质按照片估算。 |
| 图书馆西立面、音乐厅南阶 | [草坡看音乐厅与图书馆](https://www.scut.edu.cn/_upload/article/images/99/16/f8f9d32d4384b68fb342538994e4/4d5c6fe2-8730-4fd2-a7c7-0e514b62ae6e.jpg)、[图书馆背面原图](https://upload.wikimedia.org/wikipedia/commons/6/62/%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E5%9B%BE%E4%B9%A6%E9%A6%86Back.jpg) | 参照 63763、63772 至 63776 恢复端墙和弧形白色侧翼。连廊取 63777 与 63788，南阶取 36765、36766、36770、36773 的方向和范围。台阶数、音乐厅屋顶分缝、门洞和内部通行条件未实测。 |
| 文雍广场旗台 | [广场与旗台俯视](https://upload.wikimedia.org/wikipedia/commons/d/d2/%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E4%B8%AD%E5%BF%83%E5%B9%BF%E5%9C%BA_20220212.jpg)、[旗杆与草坪近照](https://www.scut.edu.cn/_upload/article/images/dd/d8/5cf0a3b94e119cee8f05db0d84ce/b4875d4c-f39a-4fa6-a996-20bdcb830451.jpg) | 草坪边缘取 37635、37637。38353 至 38361 呈约 20° 间隔，沿整圈布置 18 道主要分隔带。环带宽度和明暗参照 38371、38388、38491、38633、38634、38637 与航拍。旗台仍沿用原轴线上的位置。 |
| 韵湖折桥 | [韵湖西岸与跨湖桥](https://www.scut.edu.cn/_upload/article/images/92/39/3e79e05042e290e9672d2d4e418e/c565bd4b-88ce-49e7-afb4-aaa1fee59e74.jpg)、卫星影像、公示图 40519 至 40523、38746、38686 至 38688 | 原模型的南北向连接段位于 X=37 米，按两侧边线中点调整至 X≈43.12 米。两段桥面按图线分别宽约 7.91、8.03 米。西侧平台沿 38687 延伸，模型以桥面三角形提供步行高度。梁底、桥墩、绿篱及花槽高度按近景估算。 |
| 韵湖西岸台阶、韵湖北段 | 以韵湖西岸近景为准。另参考校内其他角度的[教学楼与水面](https://www.scut.edu.cn/_upload/article/images/19/6f/e7b9a01d46ea87c93fd159b4697b/37a74a57-fb4e-476f-8edc-ad816bd05b4c.jpg)、[近岸铺装与倒影](https://www.scut.edu.cn/_upload/article/images/31/51/bbd4e364463a961ed9058a83bb87/6af45150-0ee3-4710-8bc1-cf907995657b.jpg)，仅比较铺装和水面效果，未凭后两张照片定位。 | 以 38667 至 38670、37415、37421 至 37424、39604、39607 至 39609 等地面线分出三段临水台阶。共 26 个方形树池采用 38691 至 38723、39619 至 39632 中的闭合图元，排除重叠图线。踏面标高、树种和树冠按现场照片估算。 |

### 音乐厅西侧、南阶及下坡车道

- [华工音乐厅原图](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/a7cbdcd8-a3f2-4c56-9e54-a72fe5229c79.jpg)为 4368 × 2912 像素，拍摄日期未核实。对照百度街景 2019 年 10 月的[西侧双门](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091123439782P&pos=1_7&z=4&from=PC)、[梯脚与铺地](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091123439782P&pos=2_7&z=4&from=PC)和[另一侧斜视](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091123427402P&pos=1_7&z=4&from=PC)，白色双门下有一段单独的短梯。沿弧墙上行的长梯经过中段门洞，通向黑色百叶旁的上层入口。照片中这两处楼梯都在西侧，不能据此推断南阶级数。
- 公示图 63778 至 63787 给出各段弧线和转折，36555 至 36572 给出偏心的上层屋面。下部墙身按照片比例向内收，山坡从墙脚处退让。南阶按 36765、36766、36770、36773 的位置收窄并接入弧墙。模型西侧长梯暂取下段 12 级、上段 24 级，白门短梯暂取 13 级，南阶沿用 17 级。踏步、窗距、门槛和面板尺寸都缺少实测值。
- [上层入口及百叶](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091123502032P&pos=1_7&z=4&from=PC)与[车道下坡方向](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091123502032P&pos=2_7&z=4&from=PC)取自同一全景。车道沿 22435 的草地直边往楼内下降。图中可辨认挡墙、栏杆、双向箭头、中线和黄黑减速带。相邻的[草地近景](https://mapsv0.bdimg.com/?qt=pdata&sid=09004800121910091123502032P&pos=2_0&z=4&from=PC)能看到沿车道排列的汀步。石板数量和间距按画面比例估算。模型暂按宽 7.1 米、斜坡水平长 22.5 米、相对地表下切 2.94 米处理。叠加校道地势后两端高差约 3.3 米，未取得竣工剖面或近期测量数据。模型止于可见的车库口，未推断地下路线。

### 图书馆正门近景复核

- 用上表华工官网 7493 × 4996 正面原图核对柱脚、柱头、雨棚前沿两排面板及栏杆竖杆。与 2022 年 2 月 12 日广场航拍和 2010 年侧照交叉核对，前排四根圆柱落在两段楼梯之间，雨棚后缘另有四根短柱。侧照可以看见上段梯板的斜底和侧边栏杆。照片不能确认雨棚内侧的构造和楼梯底部的全部支承。
- 2022 年航拍原图为 3317 × 2211 像素。以左上角为原点，截取横坐标 1340 至 1890、纵坐标 779 至 1159 的入口区域。在柱间和右侧分列取灰度均值，上段在裁剪图约第 212 至 262 行出现约 14 道边线，下段在约第 273 至 341 行出现约 18 道边线。官网正面照中下段被草坪字挡住一部分，上段明暗边界也有重叠。暂按由下往上 18 级、14 级建模。保留原有入口地坪与广场约 4.12 米的模型高差，按等高分配，级数与标高仍待实测。
- 航拍中部外墙可见白色中梃的成对长窗，两对之间只有一扇窄窗。下两层与上部窗列错开半个开间。面板分缝、玻璃反射和铺石纹理根据照片比例与模型中的广场生成。玻璃只从入口朝外取景一次，斜视时有近似误差。
- 圆形铺装、树池与入口共用同一标高基准，避免低处湖岸把面层拉弯。南侧两段阶梯之间以平滑坡面过渡到原有道路。这是对模型交叠的修正，现场排水坡度尚无测量依据。
- `study/walkcheck.py` 另从导出的三角面核对各级踏面和平台的范围、标高与首级净高，避免只检查栅格而漏掉被铺地盖住的台阶。

`study/walkcheck.py` 会检查折桥的两处转弯、落脚点、台阶和屋面控制线。0.5 米步行栅格可能合并相邻踏步。图纸反映规划与测绘资料中的相对位置，照片缺少统一的镜头参数和拍摄日期，不能由此确认每处现状或测量精度。

## 教学区近景与体育区绿坡

以下照片分别提供建筑正面、庭院内部和校道视角。同一处的院系名、楼号和几何位置分开核对。图元编号沿用上文的 2023 年公示图，尺寸均在地图的本地坐标系中计算。

| 位置 | 公开资料 | 采用的细节与局限 |
| --- | --- | --- |
| 南门中轴、B3、B4 | [法学院网站的南门全景](https://www2.scut.edu.cn/_upload/article/images/db/7e/6fab351b40a9b52fa134b1635220/2191c99c-cb29-45ad-8a30-f55121fc3f1d.jpg)、[中轴草地与横路](https://www2.scut.edu.cn/_upload/article/images/34/f3/a41572f0474e8933cfe0df8abd63/532ea504-777b-48d5-bc35-c03c23b74540.jpg) | 从校名石看向教学区，两侧楼角有蓝绿色玻璃和白色横挑板。按全景补五段草地两侧的矮篱和方形灌木，横路留出开口。B4 的转角参考全景，门厅另参考下文所列视频。 |
| B1 前校道、国际教育学院门厅 | [环校跑中的 B1 立面](https://www2.scut.edu.cn/_upload/article/images/34/f3/a41572f0474e8933cfe0df8abd63/6f57200f-398d-4cb7-8525-c904e0446cae.jpg)、[斑马线与灯杆](https://www2.scut.edu.cn/_upload/article/images/34/f3/a41572f0474e8933cfe0df8abd63/daca1571-69b4-48fb-a2f2-0de47c622206.jpg)、[国际教育学院](https://www2.scut.edu.cn/sie_cn/) | 临路深色窗带、竖向砖柱、入口和院名按照片比例定位。教学区路灯采用带拉索的悬臂。12 处过街线按道路切向布置，中心虚线避开条纹。路侧铺装分缝及提示砖是推定做法，未逐处确认。 |
| B3 外立面 | [计算机学院外景](https://www2.scut.edu.cn/cs/2019/0712/c40762a588687/page.htm)中的[玻璃转角](https://www2.scut.edu.cn/_upload/article/images/c2/59/52a509494f0db81ae4f6a904c7df/a1047eb5-7550-4b87-859e-3881c97def2d.jpg)、[山墙高窗](https://www2.scut.edu.cn/_upload/article/images/c2/59/52a509494f0db81ae4f6a904c7df/db64cf38-7ba4-406b-8d00-344786e2f77e.jpg)、[竖向砖肋](https://www2.scut.edu.cn/_upload/article/images/c2/59/52a509494f0db81ae4f6a904c7df/d62d1f18-19e2-4b93-9e49-30cb09a5219d.jpg)和[白色外廊](https://www2.scut.edu.cn/_upload/article/images/c2/59/52a509494f0db81ae4f6a904c7df/c2a08e95-961a-4911-ab91-7fb7c04b237b.jpg) | 用侧面照片辨认窗格、挑板与砖墙的前后关系。窗宽和构件出挑量由照片估算。 |
| B3 内庭、计算机学院题字石 | [庭院组图](https://www2.scut.edu.cn/cs/2019/0712/c40762a588697/page.htm)中的[庭院俯拍](https://www2.scut.edu.cn/_upload/article/images/e1/13/912139df43358ddae239833cfbde/d8014ab6-7314-45c0-aa5f-d7311b12f4c4.jpg)和[廊下视角](https://www2.scut.edu.cn/_upload/article/images/e1/13/912139df43358ddae239833cfbde/e6d4f347-2317-4af9-8942-65279fb36bd7.jpg)、[树丛组图](https://www2.scut.edu.cn/cs/2019/0712/c40762a588698/page.htm)中的[题字石近照](https://www2.scut.edu.cn/_upload/article/images/9a/41/30d3060d44899dde82ae522db42b/a18c024b-cabd-4ff4-b881-a3e28686de9f.jpg)与[林下草地](https://www2.scut.edu.cn/_upload/article/images/9a/41/30d3060d44899dde82ae522db42b/1d3c8afe-b55f-4684-946c-6700ccb1b305.jpg) | 内庭按 22443 设置双层平台、方树池、桌椅和栏杆。B5、B7 只参考 22444、22445 的范围，树位及外围铺装暂为示意。石块落位按林地与楼体关系估计，省略文字。 |
| 法学院题字石 | [法字石与西侧连廊](https://www2.scut.edu.cn/_upload/article/images/7e/63/d891fddb4169b4d5a6a11b7af398/d8814987-6720-498a-94b6-0e924d9938a5.jpg)、[法学院](https://www2.scut.edu.cn/law/39715/list.htm)、[新闻与传播学院](https://www2.scut.edu.cn/communication/) | 补 B9 西侧浅色柱廊、楼前矮篱、院名及题字石。石材形状、字形和距楼距离为近似值。 |
| B11 露天剧场 | [艺术学院概况](https://www2.scut.edu.cn/art/5749/list.htm)中的[剧场与圆厅实景](https://www2.scut.edu.cn/_upload/article/images/8c/26/cbda2fef44eab6299fbebeb701df/575457a0-cbb6-48d9-b00b-9199c7b9aee0.jpg) | 三段看台、两条放射状过道、草坪及横向铺装按图线重建。座面高度及级数由照片估算。圆厅前的两段踏步、斜向通道和侧墙参考 39723 至 39780、39801 至 39837 中的线段。台地标高和连廊仍待测量。 |
| 体育馆东侧绿坡、泳池西侧绿坡 | [规划图山体图层](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf) | 以十组相邻坡线限定绿地起伏，避开道路、水面和建筑。图上没有可用的坡高标注，模型采用平滑起伏与渐变边缘，不能用来测量实际坡度。 |

### 剧场和绿坡如何复核

- 剧场旧中心约为 (149, 413.1)。对照 39839 至 39844 六段圆弧得到新中心 (153.44, 401.26)，移动约 12.65 米。该数值表示两个模型中心的间距。内外半径约 10.03 和 14.51 米。草坪参考 39906、39912 至 39915，横向铺装参考 39874 至 39903。
- 从草坪向 251°、341° 两条过道和 300° 看台采样，角度从当地坐标正东逆时针计算。`study/walkcheck.py` 检查高度连续性和通行状态。步行栅格间距为 0.5 米，重复采样不会增加原始精度。
- 校道路侧分缝沿 32 条道路的偏移线铺设，并按车行道和建筑等边界裁切。除南桥两处支路坡口外，过街线按 12 处位置分别向两岸预留树池间隙。每处沿过街方向从路缘到路缘取 37 个点，核查贴地高度与切换步行模式时的落脚空间。
- 西侧八组坡线取 44348、45494、44359、44349、44377、44381、44388、44601 及各自相邻的坡线，东侧两组取 43619 与 43615 及相邻坡线。配对编号和估计高度见 `relief.py` 的 `BANKS`。坡面、树木根部与步行高度共用网格。
- 学院名称另核对了[环境与能源学院](https://www2.scut.edu.cn/cese/)和[软件学院](https://www2.scut.edu.cn/sse/lxwm/list.htm)的公开地址。照片与图纸年代不同，不能确认每一处改造后的现状。

## 岸线采样

沿琴湖西岸 42901 段、湖心岛和月湖外缘每隔 1 米采样，计算各点到模型最近水岸的平面距离。该项检查只反映模型与所用图线的吻合程度，无法据此推算现场精度。

B1 旁池塘部分边界受道路裁切，与图线上完整闭合的水面仍有差异，最大相距约 3.79 米。该处需要现状测量确认道路与岸线的位置。

## 复核方法

平面数据在 `source/lines.json`。下列数字是图元编号，供回查使用。不同年份的参考资料不能合并当作同一天的测绘成果。

- `terrain.py` 中的 `qin_bank` 使用 42901 号实测段及相邻堤岸图元。湖心岛采用 30566 至 30572，东侧小水面采用 30575。月湖采用 36648 至 36658 及相邻闭合段，B1 旁水体采用 30616 至 30620。断线处直连，道路范围裁切。
- `relief.py` 中的 `HILLS` 记录四组山体图元。网格间距 2 米，步行栅格间距 0.5 米，高度量化间距 0.05 米。以上是采样分辨率，实际地形误差未知。
- `lakeside.py` 中的折桥、亭台与 `village.py` 中的补建构件使用同一坐标系。游泳场看台采用 48347 至 48353。
- 重新构建后运行 `python study/walkcheck.py`。检查桥面、亭台、道路与湖面是否重叠、岛岸衔接和山体步行高度。测试验证模型与栅格一致性，不代表对实景的测量误差。

要验证全校区一比一精度，仍需要同一时间、同一坐标和高程基准的竣工总平面、建筑立面、正射影像或激光点云，以及未参与拟合的独立控制点。应分别报告平面偏差和高度误差，并按采集日期复查施工区域。

## 校方照片索引

以下链接按管委会[校园风光](https://www2.scut.edu.cn/scutnxq/8512/list.htm)中的图片顺序排列。航拍所示三角路口旁可见一方亭，岛桥位置另外参考导览图。

- [教学区](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/518c310e-0297-4a5f-be1b-ee18eff83314.png)
- [南门广场](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/c2c87c9e-cbdc-4ff9-8628-afa2fca8931f.jpg)
- [图书馆](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/db6900b9-5f2c-4d40-9eaa-9cc167fd645b.jpg)
- [学术大讲堂](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/d0b19fac-6133-4a18-b66e-f385733b2abd.jpg)
- [音乐厅](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/a7cbdcd8-a3f2-4c56-9e54-a72fe5229c79.jpg)
- [教学楼群与韵湖](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/8eb43e75-6558-4c81-86b0-155bbab54a3b.jpg)
- [体育馆](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/29dc3e25-b8db-476d-860c-c019adb04100.jpg)
- [仁厚里](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/a8077aa4-2897-427f-8111-fd8311ba90cf.jpg)
- [湖心岛](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/a6fab3e7-ac2d-4d51-852a-bca86e314a52.jpg)
- [一方亭](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/78d38c23-addb-4876-8521-ced5886a926b.jpg)
- [榕树](https://www2.scut.edu.cn/_upload/article/images/7b/78/dfbee3a9420dad73b358384c4bae/ed214964-7882-4507-8e4b-2743812b22db.jpg)

[仁厚里建筑标注航拍原图](https://www2.scut.edu.cn/_upload/article/images/18/a2/d5a8fcd64e46861effc6cab910d3/ec7859d8-a1a3-4ade-b822-96ee2897e99f.jpg)可核对祠堂、八角亭和休闲空间的相对位置。[校区导览大图](https://www2.scut.edu.cn/_upload/article/images/93/4f/cd5b74b84b9da6321eab063d23de/9f22b701-d479-4ca9-a8d5-24644d2673a8.jpg)可核对地名和步行连接。

## 学校校园风光图集

[学校图集](https://www.scut.edu.cn/new/9284/list.htm)的大学城校区部分另有 12 张照片。这里按画面内容标注，名称仅供检索。照片中能看到部分早期铺装和绿化，拍摄时间未标明。

- [花带与教学楼](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/b85a0bdb-12e0-4066-a851-8d6f5e1e0650.jpg)
- [连廊与内院](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/d6a43fa4-23c9-4a04-8da3-d02f7a012e9d.jpg)
- [红砖立面与草坪](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/537b2431-b651-4613-ac96-52348251af21.jpg)
- [阶梯水景与铺地](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/e857ac6e-aeec-4989-b6ce-91755c242184.jpg)
- [旗台与广场](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/01d76ba0-2ab3-4e3e-9989-aa496d5aa9bc.jpg)
- [前广场与绿岛](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/4b25f823-16e3-4a44-bf8c-44f2979edaf5.jpg)
- [教学主楼与跨水平台](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/66ead7a4-9e7e-4a39-94c2-74ba9c233729.jpg)
- [中庭与白色构架](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/72e8758b-6d3e-4334-8ce6-5d659151085f.jpg)
- [弧形裙楼与窗带](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/98bb756a-f981-4cc2-a8dc-c5f3c5d40245.jpg)
- [水上曲桥](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/c4874f3b-227a-41a4-9744-18d611a95019.jpg)
- [入口柱廊与台阶](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/b1ee9c39-7d64-464f-831d-9debefbfbf86.jpg)
- [临水栏杆与建筑群](https://www.scut.edu.cn/_upload/article/images/77/22/a2790f5943289f4fe2d7e74a28aa/72b50c15-c60a-4cbd-a3a9-894a6851c4f5.jpg)

## 其他公开图像

[Wikimedia Commons 校区图集](https://commons.wikimedia.org/wiki/Category:University_Town_Campus_of_South_China_University_of_Technology)共收录下列 37 个文件，包括一张总图。各页列有拍摄者、时间和许可。以下为查阅索引，其中只选用能确定位置和朝向的图像辅助建模。

- [Campus Plan of SCUT UTC (2018)](https://commons.wikimedia.org/wiki/File:Campus_Plan_of_SCUT_UTC_%282018%29.jpg)
- [SCUT Lake at dusk](https://commons.wikimedia.org/wiki/File:SCUT_Lake_at_dusk.jpg)
- [SCUT Lake from A4](https://commons.wikimedia.org/wiki/File:SCUT_Lake_from_A4.jpg)
- [SCUT NERC-TRR](https://commons.wikimedia.org/wiki/File:SCUT_NERC-TRR.jpg)
- [SCUT Road C10C17](https://commons.wikimedia.org/wiki/File:SCUT_Road_C10C17.jpg)
- [SCUT University Town Campus Namestone](https://commons.wikimedia.org/wiki/File:SCUT_University_Town_Campus_Namestone.jpg)
- [South China University of Technology South Campus](https://commons.wikimedia.org/wiki/File:South_China_University_of_Technology_South_Campus.jpg)
- [华南理工大学大学城校区A1](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BAA1.jpg)
- [华南理工大学大学城校区A2](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BAA2.jpg)
- [华南理工大学大学城校区A3](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BAA3.jpg)
- [华南理工大学大学城校区A3B10](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BAA3B10.jpg)
- [华南理工大学大学城校区A4](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BAA4.jpg)
- [华南理工大学大学城校区A教学楼](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BAA%E6%95%99%E5%AD%A6%E6%A5%BC.jpg)
- [华南理工大学大学城校区B10前](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BAB10%E5%89%8D.jpg)
- [华南理工大学大学城校区B12星空](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BAB12%E6%98%9F%E7%A9%BA.jpg)
- [华南理工大学大学城校区中心广场 20220212](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E4%B8%AD%E5%BF%83%E5%B9%BF%E5%9C%BA_20220212.jpg)
- [华南理工大学大学城校区图书馆2010Front](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E5%9B%BE%E4%B9%A6%E9%A6%862010Front.jpg)
- [华南理工大学大学城校区图书馆2010Side](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E5%9B%BE%E4%B9%A6%E9%A6%862010Side.jpg)
- [华南理工大学大学城校区图书馆Back](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E5%9B%BE%E4%B9%A6%E9%A6%86Back.jpg)
- [华南理工大学大学城校区图书馆夜景（2014）](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E5%9B%BE%E4%B9%A6%E9%A6%86%E5%A4%9C%E6%99%AF%EF%BC%882014%EF%BC%89.jpg)
- [华南理工大学大学城校区学术大讲堂](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E5%AD%A6%E6%9C%AF%E5%A4%A7%E8%AE%B2%E5%A0%82.jpg)
- [华南理工大学大学城校区宿舍夕阳（2018）](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E5%AE%BF%E8%88%8D%E5%A4%95%E9%98%B3%EF%BC%882018%EF%BC%89.jpg)
- [华南理工大学大学城校区小湖](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E5%B0%8F%E6%B9%96.jpg)
- [华南理工大学大学城校区教学区一景（2013）](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%95%99%E5%AD%A6%E5%8C%BA%E4%B8%80%E6%99%AF%EF%BC%882013%EF%BC%89.jpg)
- [华南理工大学大学城校区教学区全景 20220313-A](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%95%99%E5%AD%A6%E5%8C%BA%E5%85%A8%E6%99%AF_20220313-A.jpg)
- [华南理工大学大学城校区教学区全景 20220313-B](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%95%99%E5%AD%A6%E5%8C%BA%E5%85%A8%E6%99%AF_20220313-B.jpg)
- [华南理工大学大学城校区教学区南北轴线 20220212](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%95%99%E5%AD%A6%E5%8C%BA%E5%8D%97%E5%8C%97%E8%BD%B4%E7%BA%BF_20220212.jpg)
- [华南理工大学大学城校区教学区正门轴线 20220313](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%95%99%E5%AD%A6%E5%8C%BA%E6%AD%A3%E9%97%A8%E8%BD%B4%E7%BA%BF_20220313.jpg)
- [华南理工大学大学城校区教学区运动场夜景（2013）](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%95%99%E5%AD%A6%E5%8C%BA%E8%BF%90%E5%8A%A8%E5%9C%BA%E5%A4%9C%E6%99%AF%EF%BC%882013%EF%BC%89.jpg)
- [华南理工大学大学城校区教学区（2018）](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%95%99%E5%AD%A6%E5%8C%BA%EF%BC%882018%EF%BC%89.jpg)
- [华南理工大学大学城校区游泳池](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%B8%B8%E6%B3%B3%E6%B1%A0.jpg)
- [华南理工大学大学城校区湖](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%B9%96.jpg)
- [华南理工大学大学城校区湖水](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E6%B9%96%E6%B0%B4.jpg)
- [华南理工大学大学城校区阶梯瀑布](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%A4%A7%E5%AD%A6%E5%9F%8E%E6%A0%A1%E5%8C%BA%E9%98%B6%E6%A2%AF%E7%80%91%E5%B8%83.jpg)
- [华南理工大学学术大讲堂夜景（2018）](https://commons.wikimedia.org/wiki/File:%E5%8D%8E%E5%8D%97%E7%90%86%E5%B7%A5%E5%A4%A7%E5%AD%A6%E5%AD%A6%E6%9C%AF%E5%A4%A7%E8%AE%B2%E5%A0%82%E5%A4%9C%E6%99%AF%EF%BC%882018%EF%BC%89.jpg)
- [大学城一角Scenery in Guangzhou, China - panoramio](https://commons.wikimedia.org/wiki/File:%E5%A4%A7%E5%AD%A6%E5%9F%8E%E4%B8%80%E8%A7%92Scenery_in_Guangzhou%2C_China_-_panoramio.jpg)
- [雅乐黄公祠和应麟黄公祠 20220313](https://commons.wikimedia.org/wiki/File:%E9%9B%85%E4%B9%90%E9%BB%84%E5%85%AC%E7%A5%A0%E5%92%8C%E5%BA%94%E9%BA%9F%E9%BB%84%E5%85%AC%E7%A5%A0_20220313.jpg)
