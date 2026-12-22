# school-map

可以在浏览器里自由飞行、贴地步行的三维校园地图。场景以华南理工大学大学城校区为原型，包含 67 个建筑模型、42 条编号车行道线和甲工路分流支路，覆盖校区及周边约 13.2 公里见方的区域。模型由 Python 生成，浏览器端使用 Three.js 和 WebGL 2。

## 校园漫游

搜索 **南天桥** 或 **北天桥** 可以俯看整座桥，按 G 进入桥面。要从地面上桥，可以搜索 **南天桥体育馆口、南天桥生活区口、北天桥网球场口、北天桥二饭口**。搜索 **南天桥桥下、北天桥桥下** 可以沿中环东路查看桥底。

- **南天桥**　体育馆侧顺坡上桥。D4 一侧沿两段主梯下桥，中央是窄推车坡。梯脚可顺着铺地往生活区走，靠校道一侧另有三级短阶。[查看南桥近景和估算依据](study/references.md#南天桥两端)
- **北天桥**　从网球场侧上桥，沿篮球场旁的梯道直下，进入 **二饭门前广场** 后可继续直行。桥面没有通往二饭二楼的支路。[查看北桥视频时间点和估算依据](study/references.md#北天桥建成后的画面)

两桥的主梯级数、推车坡宽度和落差均为估算。

搜索 **A4 北阶、A4 南门平台、A4 西翼、A4 内庭、A4 与 A5 连廊、A5、韵湖弧岸**，可以从北门、楼顶和湖边查看教学主楼。南平台中间有开口，步行时请从两侧绕行。

搜索 **图书馆正门、图书馆采光顶、图书馆西立面、音乐厅南阶、文雍广场旗台**，可从不同角度查看图书馆、音乐厅和广场。搜索 **韵湖折桥、韵湖西岸台阶、韵湖北段** 可查看湖岸。折桥的水上部分、两次转弯和西侧平台共用一套模型与步行数据。

沿南门往教学区走，可以依次搜索 **南门中轴、B1 前校道、国际教育学院门厅、B3、B3 内庭、计算机学院题字石、法学院题字石、B11 露天剧场**。搜索 **体育馆东侧绿坡、泳池西侧绿坡** 可查看体育区新补的坡面。B5、B7 内庭按图纸范围示意。照片能辨认立面分格，未提供逐栋尺寸和坡地标高。

在搜索框输入 **一方亭、湖心岛折桥、雅乐黄公祠、阶梯瀑布、月湖、韵湖或游泳场**，可直接跳转到对应机位。新增的琴湖岸线、湖心岛、B1 旁水面和四组山体均与步行数据共用几何依据。地形等高距暂按 1 米估算，楼高与局部细节尚未实测。

搜索 **E2 与 E3 北台阶、B12 南广场、B13 东广场、生活区田径场、C6 南排球场、西三门羽毛球场、中心酒店网球场、第二冷站** 可以查看各处细节。搜索 **西亚兴安、书韵香、尚学空间、打印店、快递取件点** 可以定位店铺或服务所在楼栋。

[实景资料索引与校准记录](study/references.md)列出了校方导览和航拍、规划图、公开照片、图元编号以及每项估计的依据。

## 运行地图

仓库已包含运行资源。在项目根目录执行以下命令，然后打开 [本地地图](http://127.0.0.1:8000/)。

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory web
```

需要断网使用时，运行 `python pack.py`。它只使用 Python 标准库，把运行资源合并到 `华工大学城3D地图.html`，可双击打开。使用支持 WebGL 2 的新版 Chrome 或 Edge。

## 操作

| 功能 | 操作 |
| --- | --- |
| 定位 | 输入楼号或地名，例如 B11、C3、甲工路，按回车 |
| 移动与转向 | WASD 移动，左键拖动或方向键转向，滚轮沿视线前进或后退 |
| 高度与速度 | E 上升，Q 下降，Shift 加速，V 精细移动 |
| 漫游 | G 切换飞行与步行，双击地面或点击小地图前往 |
| 显示 | B 切换春季花木，H 隐藏或恢复界面，Home 返回校园 |
| 触屏 | 左摇杆移动，右侧滑动转向，双指捏合控制进退 |

## 重新建模

建议使用 Python 3.13 和独立虚拟环境。仓库包含校区几何数据和周边地图切片，生成场景时无需再访问地图服务。下面的命令均从仓库根目录执行。

```sh
python -m pip install -r requirements.txt
python region.py
python horizon.py
python city.py
python navigation.py
python study/walkcheck.py
python pack.py
```

| 目录或文件 | 用途 |
| --- | --- |
| `source/` | 楼翼、道路、草地、题字和建筑构件 |
| `data/` | OpenFreeMap 矢量切片与精简后的 OpenStreetMap 标注数据 |
| `region.py`、`horizon.py` | 区域模型、地面纹理、地平线及地名索引 |
| `city.py`、`terrain.py`、`studio.py` | 组织校园场景、定位道路与水体、生成网格 |
| `lakeside.py`、`relief.py`、`village.py` | 琴湖、桥亭、相对地形与仁厚里建筑 |
| `sports.py`、`site_details.py` | 运动场地、E 区台地、广场、冷站和商店 |
| `teaching.py` | A4 教学主楼、A5、连廊、入口台地和韵湖北岸 |
| `library.py`、`square.py`、`yunlake.py` | 图书馆前后楼、音乐厅连廊、中心广场及韵湖折桥和驳岸 |
| `campus_views.py`、`roadside.py` | 教学区立面与内庭、B11 露天剧场、过街线及中轴绿篱 |
| `bridges.py`、`bridgeheads.py` | 南北天桥、二饭门前广场、桥头铺地和过街坡口 |
| `navigation.py` | 生成步行高度和近地遮蔽数据 |
| `web/` | 网页、Three.js、纹理、模型和搜索数据 |
| `study/` | 桥面和台阶步行采样、键盘与触屏回归测试 |

修改湖岸、绿地、天桥走向或路网后，需从 `python region.py` 开始更新小地图。只调整校园构件时，从 `python city.py` 开始即可。只修改网页时，刷新本地服务，或运行 `python pack.py` 更新离线地图。自建静态站点时，请原样提供两个 `.gz` 文件，客户端会自行解压。

### 浏览器测试

完成离线打包后，在已安装 Edge 和 Node.js 20 或更高版本的环境运行以下命令。使用 Chrome 时可先把环境变量 `BROWSER_CHANNEL` 设为 `chrome`。也可设置 `BROWSER_PATH` 指定浏览器可执行文件路径。如果浏览器限制本地文件，可将 `MAP_TEST_URL` 指向由本地 HTTP 服务提供的打包页面。

```sh
npm ci
npm test
```

## 资料和限制

- 校区平面参考[广州市规划和自然资源局公示图](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf)和[校园导览](https://www.thepaper.cn/newsDetail_forward_34022634)。外立面参考[宿舍实拍](https://www.sohu.com/a/335445885_256930)、[研究生宿舍竣工资料](https://www.gcpo.com.cn/gcpo/c100027/202605/09e93b9448424a38bfae1d9233215344.shtml)、[B11 实验室介绍](https://ugainian.com/news/n-8512.html)等。参考照片未收入仓库。
- 校外地图来自 [OpenFreeMap](https://openfreemap.org/) © [OpenMapTiles](https://openmaptiles.org/) 和 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。OpenStreetMap 数据依据 [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) 提供。Three.js 许可见 [THREE-LICENSE.txt](web/vendor/THREE-LICENSE.txt)。
- 不同年份的照片和图纸存在差异。30 条道路仍缺少能确认整段现状的照片，部分宿舍外观沿用同区参考。楼高、绿化、地形和通行条件含估算，仅供虚拟漫游，不适合测绘或真实通行判断。
