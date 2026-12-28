# Doors 3D 场景查看器（安卓大屏版）

把 [Palayop7239/DoorsFiles](https://github.com/Palayop7239/DoorsFiles) 里反编译出来的 Roblox `.rbxlx / .rbxmx` 场景，在**手机上看成 3D 立体布局**：右侧文件栏拖到中间就能看，单指旋转、双指缩放/平移。不需要 Roblox Studio，APK 内嵌全部几何数据，断网可用。

![画质选择](screenshots/quality-choice.jpg)

## 成品

| 文件 | 说明 |
|---|---|
| `dist/Doors3D-bigscreen-v1.2.apk` | 安卓壳（minSdk 21，1.6–2.2 MB），**含普通 / 高级 / 极高三档画质** |
| `dist/Doors3D-viewer.html` | 同一套逻辑的网页版，双击即开（数据内嵌，约 10 MB） |
| `dist/Doors-2D-viewer.html` | 早一版：平面图 + 结构树 + 脚本清单（约 9 MB） |
| `dist/Doors-scripts.zip` | 从全部场景里导出的 2801 个去重脚本（`.lua` + 索引） |
| `viewer/` | 两个前端模板源码（`template3d.html`、`template.html`） |
| `tools/` | 抽取脚本：`extract3d*.py` 生成 3D 几何数据，`extract6.py` 生成 2D 数据，`scripts_export.py` 导出脚本 |
| `data/data3d_ultra.json` | 最新一版几何数据（59 个场景 / 33 万个零件 / 1484 种颜色） |
| `apk-shell/` | 安卓 WebView 壳工程（清单、Activity、图标、无 Gradle 的 `build.sh`） |
| `screenshots/` | 三档画质的实拍对比图（Room 200） |

## 三档画质（以 `floor2/Room 200.rbxlx` 实测）

| 项目 | 普通 | 高级 | 极高 |
|---|---|---|---|
| 上屏零件 | 9,905 | 12,963 | 13,991（原文件全部） |
| 半透明件 | 不画 | 当实心画 | 按真实透明度混合 |
| 渲染像素（3× 屏幕） | 1.63 M | 2.54 M | 3.66 M |
| 像素密度上限 | 2× | 2.5× | 不封顶（最高 4×） |
| 耗电 | 低 | 中 | 高（选择时会提示“耗电极快”） |

![普通](screenshots/tier-standard.jpg) ![高级](screenshots/tier-advanced.jpg) ![极高](screenshots/tier-ultra.jpg)

> 极高档多出的 1,028 个零件在原文件里 `Transparency≈1`（本身不可见），所以它与高级档的画面差异只有 0.7%；真实提升是**半透明件透光 + 分辨率拉满**。

## 版本历史

- **v1.0** — 3D 大屏版：全屏沉浸、进入即收起右侧列表、3D 铺满整屏。
- **v1.1** — 进入时可选 普通 / 高级 两档，`versionCode 2`。
- **v1.2** — 增加 极高（全部零件 + 精度拉满），选该档提示耗电极快，按钮循环 `标 → 高 → 极`，`versionCode 3`。

旧版二进制未单独留档，仓库只放 v1.2（三档都在这一个包里，可随时切换）；需要旧行为可用 `viewer/template3d.html` 重新构建。

## 构建

```bash
# 1) 生成几何数据（需先把 DoorsFiles 克隆到 /tmp/DoorsFiles）
python3 tools/extract3d_ultra.py        # -> data3d_ultra.json

# 2) 注入模板
python3 - <<'PY'
t=open('viewer/template3d.html').read(); d=open('data/data3d_ultra.json').read()
open('viewer/Doors3D-viewer.html','w').write(t.replace('__DATA3D__', d))
PY

# 3) 打 APK（需 Android SDK build-tools + JDK17，脚本内路径按需修改）
cp viewer/Doors3D-viewer.html apk-shell/assets/index.html
bash apk-shell/build.sh
```

## 已知限制

- 只还原**几何**（位置 / 尺寸 / 朝向 / 颜色），没有贴图：`.rbxlx` 反编译后材质只剩颜色。
- 朝向只取 Y 轴旋转（`atan2(-R20, R00)`），忽略极少见的俯仰/翻滚。
- `Candy 2`、`floor 2` 这类把很多房间堆在一个文件里的，默认自动对准零件最密集的那一块。
- 二进制 `.rbxm / .rbxl / .zip` 无法预览，需要 Roblox Studio 或先解包。
- 没在真机上做过帧率与发热测试；极高档在老机型上可能明显掉帧。
