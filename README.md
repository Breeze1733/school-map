# 华南理工大学大学城校区三维地图

全屏显示校园建筑、道路、绿地和水体。地图不显示地名或功能面板。使用 Three.js 和 WebGL 2 渲染。

| 操作 | 鼠标 | 触屏 |
| --- | --- | --- |
| 水平旋转 | 左键左右拖动 | 单指左右拖动，也可双指扭转 |
| 调整俯仰 | 左键上下拖动 | 单指上下拖动 |
| 平移 | 右键或中键拖动，也可按住 Shift 用左键拖动 | 双指同向拖动 |
| 缩放 | 滚轮 | 双指捏合或张开 |

从斜上方打开地图。向上拖动可压低视角，向下拖动可回到垂直俯视。触控板可用横向滚动旋转，也可按住 Shift 滚动调整俯仰。

校区有 67 个建筑模型，路网包含 42 条车行中心线和甲工路分流支路。校道纵坡参考同批街景的相对高度，楼前台阶和侧坡另按可见影像与规划图建模。缺少完整的竣工标高和独立实测数据，不能保证逐处等高。[查看影像出处、踏步估读和误差范围](study/references.md#校道纵坡与建筑基底)

## 运行地图

仓库已包含运行资源。在项目根目录执行以下命令，然后打开 [本地地图](http://127.0.0.1:8000/)。

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory web
```

需要断网使用时，运行 `python pack.py`。它只使用 Python 标准库，把运行资源合并到 `华工大学城3D地图.html`，可双击打开。使用支持 WebGL 2 的新版 Chrome 或 Edge。

## 重新建模

建议使用 Python 3.13 和独立虚拟环境。仓库包含校区几何数据和周边地图切片，生成场景时无需再访问地图服务。下面的命令均从仓库根目录执行。

```sh
python -m pip install -r requirements.txt
python region.py
python horizon.py
python city.py
python navigation.py
python study/walkcheck.py
python study/gradecheck.py
python study/residencecheck.py
python pack.py
```

仅调整楼体、台阶或高程时，从 `python city.py` 开始。路网或水体轮廓改变时，还需更新底图。部署静态站点时请原样提供两个 `.gz` 文件，客户端会自行解压。

- `grades.py` 根据 `source/road-levels.json` 和 `source/residence-levels.json` 生成校道和建筑基底的相对高程。`entrances.py` 生成教学区西侧与体育区入口、南门中轴两侧的门厅和踏步。
- `wings.py` 和 `residence_site.py` 分别处理 C 区宿舍楼翼、庭院和穿过 C8、C9 中部的地面通道。`residence_slope.py` 根据 C10 到 C12 的校道采样和相邻街景，处理楼间坡道、分段台阶和两侧地面。[资料和估算范围](study/references.md#c-区宿舍地势与-c8c9-楼下通道)
- `residence_fronts.py` 处理 C4 北侧短阶、D5 北面入口和下沉车道。[C1 至 C17、D1 至 D5 的逐栋核对记录](study/residences.md)
- `concert.py` 生成音乐厅曲墙、屋面、西侧外梯与下坡车道。南阶和图书馆连廊由 `library.py` 接入。[照片、图线和高差估算](study/references.md#音乐厅西侧南阶及下坡车道)
- `navigation.py` 生成静态地面阴影。桥面、坡口和台阶采样只用于离线几何检查。
- 修改网页后运行 `python pack.py` 更新单文件版。浏览器操作测试使用 Node.js 20 或更新版本，运行 `npm ci` 和 `npm test`。默认浏览器为 Edge，可用环境变量 `BROWSER_PATH` 指定 Chromium 可执行文件。

## 资料和限制

- 校区平面参考[广州市规划和自然资源局公示图](https://ghzyj.gz.gov.cn/attachment/7/7397/7397365/9127719.pdf)和[校园导览](https://www.thepaper.cn/newsDetail_forward_34022634)。外立面参考[宿舍实拍](https://www.sohu.com/a/335445885_256930)、[研究生宿舍竣工资料](https://www.gcpo.com.cn/gcpo/c100027/202605/09e93b9448424a38bfae1d9233215344.shtml)、[B11 实验室介绍](https://ugainian.com/news/n-8512.html)等。参考照片未收入仓库。
- 校外地图来自 [OpenFreeMap](https://openfreemap.org/) © [OpenMapTiles](https://openmaptiles.org/) 和 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。OpenStreetMap 数据依据 [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) 提供。Three.js 许可见 [THREE-LICENSE.txt](web/vendor/THREE-LICENSE.txt)。
- 不同年份的照片和图纸存在差异。30 条道路仍缺少能确认整段现状的照片，部分宿舍外观沿用同区参考。楼高、绿化、地形和通行条件含估算，仅供查看地图，不适合测绘或真实通行判断。
