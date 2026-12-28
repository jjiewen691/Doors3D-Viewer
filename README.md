# Doors 3D 场景查看器（安卓 + Windows）

把 [Palayop7239/DoorsFiles](https://github.com/Palayop7239/DoorsFiles) 里反编译出来的 Roblox 场景，在**手机或电脑上看成 3D 立体布局**：右侧文件栏拖到中间就能看，单指旋转、双指缩放/平移。不需要 Roblox Studio，数据内嵌，断网可用。

**v1.3 新增：左上角「导入」按钮 —— 可以自己选手机/电脑里的 `.rbx`、`.rbxl`、`.rbxm`、`.rbxlx` 文件，当场解析并查看。**

![画质选择](screenshots/quality-choice.jpg)
![导入自己的文件](screenshots/import-ok.jpg)

## 成品

| 文件 | 说明 |
|---|---|
| `dist/Doors3D-bigscreen-v1.3.apk` | 安卓包（minSdk 21，2.2 MB），含三档画质 + 导入，可直接覆盖安装 v1.2 |
| `dist/Doors3D-Windows-v1.3.zip` | Windows 版：解压后双击「启动.bat」，用 Edge/Chrome 的应用窗口打开（无地址栏），同样带导入 |
| `dist/Doors3D-viewer.html` | 网页版（双击即开，约 10 MB），功能与上面一致 |
| `dist/Doors-2D-viewer.html` | 更早的 2D 版（平面图 + 结构树 + 脚本清单） |
| `dist/Doors-scripts.zip` | 从全部场景导出的 2801 个去重脚本（`.lua` + 索引） |
| `viewer/template3d.html` | 3D 前端源码（未注入数据，含 XML + 二进制导入解析器） |
| `tools/` | 抽取脚本：`extract3d*.py` 生成 3D 数据，`extract6.py` 生成 2D 数据，`scripts_export.py` 导脚本，`ref_parse.py` 是二进制格式的参考解析器（Python 版） |
| `data/data3d_ultra.json` | 内置几何数据（59 个场景 / 33 万零件 / 1484 色） |
| `apk-shell/` | 安卓 WebView 壳工程（含文件选择器、清单、图标、无 Gradle 的 `build.sh`） |
| `screenshots/` | 三档画质 + 导入成功的实拍图 |

## 导入功能

- **XML 视角（`.rbxlx` / `.rbxmx`）**：完整支持。位置、尺寸、朝向、颜色、透明度都能读，和内置数据走同一条渲染管线（普通 / 高级 / 极高一样生效）。
- **二进制视角（`.rbxl` / `.rbxm` / `.rbx`）**：内置 LZ4 块解压 + 块结构解析，支持标准 48 字节 CFrame 排布。实测本仓库自带的 `floor2/all my floor 2 rooms fr.rbxl` 属于第三方转换器生成的畸形二进制（220/220 条旋转都对得上，但位置丢失、尾部还有 0x89 垃圾块），这种会明确提示「几何编码认不出」，请用 Roblox Studio 另存为 `.rbxlx` 再导入。
- 导入的数据只在内存里，刷新页面即消失；不会上传任何文件。

## 三档画质（以 `floor2/Room 200.rbxlx` 实测）

| 项目 | 普通 | 高级 | 极高 |
|---|---|---|---|
| 上屏零件 | 9,905 | 12,963 | 13,991（原文件全部） |
| 半透明件 | 不画 | 当实心画 | 按真实透明度混合 |
| 渲染像素 | 1.63 M | 2.54 M | 3.66 M |
| 像素密度上限 | 2× | 2.5× | 不封顶（最高 4×） |
| 耗电 | 低 | 中 | 高（选择时提示“耗电极快”） |

![普通](screenshots/tier-standard.jpg) ![高级](screenshots/tier-advanced.jpg) ![极高](screenshots/tier-ultra.jpg)

> 极高档多出的 1,028 个零件在原文件里 `Transparency≈1`（本身不可见），所以它与高级档画面差异只有 0.7%；真实提升是**半透明件透光 + 分辨率拉满**。

## 版本历史

| 版本 | 内容 |
|---|---|
| v1.0 | 3D 大屏版：全屏沉浸、进入即收起列表、3D 铺满整屏 |
| v1.1 | 进入时可选 普通 / 高级，`versionCode 2` |
| v1.2 | 增加 极高（全部零件 + 精度拉满），`versionCode 3` |
| **v1.3** | **左上角导入 RBX 文件 + 出 Windows 版**，`versionCode 4` |

v1.0 / v1.1 的二进制没有单独留档；它们的界面与数据都在最新版里（三档随时切换）。

## 构建

```bash
# 1) 生成几何数据（需先把 DoorsFiles 克隆到 /tmp/DoorsFiles）
python3 tools/extract3d_ultra.py        # -> data3d_ultra.json

# 2) 注入模板
python3 - <<'PY'
t=open('viewer/template3d.html').read(); d=open('data/data3d_ultra.json').read()
open('viewer/Doors3D-viewer.html','w').write(t.replace('__DATA3D__', d))
PY

# 3) 安卓（需 Android SDK build-tools + JDK17，脚本内路径按需修改）
cp viewer/Doors3D-viewer.html apk-shell/assets/index.html
bash apk-shell/build.sh

# 4) Windows：把同一个 html 放进一个文件夹，配「启动.bat」（用 msedge --app 打开），zip 即可
```

## 已知限制

- 只还原**几何**（位置 / 尺寸 / 朝向 / 颜色），没有贴图：反编译后材质只剩颜色。
- 朝向只取水平旋转（Y 轴 yaw），忽略俯仰 / 翻滚。
- 二进制文件只解析 INST / PROP 块里的几何属性，网格、贴图、脚本都不读。
- `Candy 2`、`floor 2` 这类把很多房间堆在一个文件里的，默认自动对准零件最密集的一块。
- 手机端导入超大文件（>60 MB）会明显卡顿甚至内存不足；桌面端宽裕些。
- 没在真机上做过帧率与发热测试；极高档在老机型上可能明显掉帧。
