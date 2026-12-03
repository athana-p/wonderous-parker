# 帕克的旅行 · 立体版（wonderous-parker）

这是剪纸版「帕克的旅行」（GitHub: athana-p/parker-trip，网址 athana-p.github.io/parker-trip/）的 3D 画风升级版。剪纸版已经定格，不再加新内容；所有新工作都在这个仓库里做。

## 开始工作前
- 先读 `PROGRESS.md`（这个项目的进度和做法），需要了解剪纸版时读 `paper/PROGRESS.md`。
- 3D 素材怎么建模、渲染，读 `blender/README.md`。

## 用户的老规矩
- 用中文沟通。改现有代码，不推倒重写。中英文文字（`js/strings.js`）都要有。
- 存档只能升级加迁移，绝不清空（`js/save.js`）。静音设置照旧。原则：不让玩家内疚。
- 每个阶段结束：手机尺寸（390×844）测试并截图，修好明显的问题，更新 `PROGRESS.md`，提交并推送到 GitHub，把整个项目打包成 zip 发给用户，然后停下来等。
- 不清楚的地方问一个简短的问题。
- 用户给的文字（比如纸条内容）要原样使用。

## 和剪纸版隔离（同一个域名，浏览器当成同一个网站）
- 本地存储的名字一律用 `wonderous-parker-` 开头，绝不能用或改 `parker-trip-` 开头的（那是剪纸版的存档和设置）。
- 离线缓存叫 `wonderous-parker-vN`（`sw.js`），每次发布都把 N 加一；清理旧缓存时只清自己名字开头的。

## 发布
- 这个仓库就是网站本身（GitHub Pages，main 分支，根目录）。提交时在提交说明里写清楚做了什么。
- 渲染用的 Blender：`pip install bpy`（5.3，需要 Python 3.13），装在项目外面的虚拟环境里，不要提交进仓库。
