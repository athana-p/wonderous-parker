# 毛毡风格的渲染（Blender，代码生成）

用户参考 Midjourney 的「毛毡 / 黏土微缩模型」风格，选了 B 方案：用 Blender（Cycles）把场景和帕克的每个动作预先渲染成图片，再放进现在的 2D 游戏里。这个文件夹里是全部建模和渲染脚本，没有模型文件，什么都是代码搭出来的。

## 安装

Blender 作为 Python 模块安装，不需要单独的程序：

```bash
python3 -m venv /path/to/venv
/path/to/venv/bin/pip install bpy        # 5.3，约 400 MB；需要 Python 3.13
```

venv 不放在项目里，也不打包。

## 文件

- `lib.py`：工具函数。
  - 材质：毛毡 `felt`（有光泽边、透一点光、细绒凹凸）、亮面 `glossy`（眼睛、鼻子、金色）、木头 `wood`、发光 `glow`。
  - 形状：融球 `blob`、管子 `tube`、圆角盒、基本几何体 `prim`。
  - 绒毛 `fur`：一层又短又密的毛发粒子。
- `parker.py`：帕克。
  - 白柴犬，头大腿短，配色和胸背带照他本人。
  - 身体、头、腿、尾巴都是融球烤成的网格，用空物体搭骨架。每个部件是刚体，所以动画帧之间绒毛不会闪。
  - `build(face, mouth)` 的表情：`open` / `sleep`（闭眼）/ `happy`（^^）；嘴：`smile` / `open`（吐舌头）。
  - `pose(P, sit, lie, walk, phase, wag, heading, ...)` 摆姿势，参数和 three.js 样张一样。
- `yard.py`：雪天傍晚的院子。
  - 小屋：叠板墙、陶瓦屋顶上压着厚雪、门上的小山墙和爪印牌、拱形门、门灯、门廊、两扇亮着的窗户和花箱、烟囱。
  - 木头信箱（金色爪印、小星星灯）、篱笆、灌木、背后挂着金球和小灯的雪松和白色圆树、毛毡云朵。
  - 小道具：碗、郁金香花盆、糖果球、雪包。
  - 还有一朵毛毡蒲公英 `dandelion`。
- `render_sample.py`：渲染样张。
  - 背景一张（780×1688），帕克各帧（透明背景，只带他自己的影子），一朵蒲公英，外加 `meta.json`（裁剪位置、帕克站的点、每单位多少像素、窗户的位置）。
  - 用法：`python render_sample.py OUT [quick] [all|bg|parker]`。加 `quick` 是小尺寸、少采样、没有绒毛，用来快速看构图。
  - 镜头：60mm，按垂直方向取景（传感器高 77.9mm），画面 1560×1688（两屏宽），在 (0, -11.5, 2.1)，往上抬 0.5°，有景深。镜头参数写进 `meta.json` 的 `cam`，页面用它算投影。
  - 背景分两层：`yard_far`（篱笆后面：天空、云、树、远处雪地）和 `yard_near`（院子，上半透明）。用法里的 `bg` 会两层一起渲染。
  - 渲染后依次运行 `fade_edges.py`（淡化帕克影子的边缘）和 `pack_webp.py`（转成 WebP，并删掉 PNG）。
  - 颜色：Standard 显示，曝光 -0.4；暖色天空渐变加暖色太阳光。

## 渲染时间（4 核 CPU，没有显卡）

- 背景：约 10 分钟。
- 帕克一帧：约 1 分钟（带绒毛）。

## 多时段、多季节（`render_variants.py`）

- 一次运行渲染一个季节：`python render_variants.py OUT seasons=winter parts=bg,pk`，然后 `seasons=spring parts=bg`。
  - `tods=` 可以只选部分时段；加 `quick` 是小尺寸预览。
- 时段的样子写在 `LOOK` 里：天空四段颜色、天空亮度、太阳（颜色、强度、方向）、窗光、屋里的灯、路灯、小彩灯、曝光。
- 季节：`yard.apply_season(M, 'spring')` 把雪换成草地，白圆树换成樱花，收起所有带雪的东西（`SNOWY` 里的名字），再撒上草丛和小花。
- 输出：
  - `OUT/{季节}_{时段}_far.png`：远景，半分辨率，本来就是虚的；
  - `OUT/{季节}_{时段}_near.png`：近景；
  - `OUT/pk_{时段}/`：帕克各帧和蒲公英，每个时段单独打光；
  - `meta.json`：记录渲染了哪些组合（`variants`、`pk_tods`）。
- 下雨不单独渲染：页面在春天的画面上叠雨丝，再整体压暗。
- 渲染完以后，每个 `pk_*` 文件夹先跑 `fade_edges.py`，再对所有文件夹跑 `pack_webp.py`。
- 耗时：冬天每个时段约 6 分钟，春天约 4 分钟，帕克一套约 3 分钟。
