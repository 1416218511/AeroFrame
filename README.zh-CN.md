# AeroFrame 航帧

[English](README.md) | **简体中文** | [한국어](README.ko.md) | [日本語](README.ja.md) | [Español](README.es.md) | [Português](README.pt.md) | [العربية](README.ar.md)

一款面向航拍场景的 Windows 桌面工具：从 DJI 无人机视频中抽帧导出高分辨率照片，把遥测数据写入 EXIF，导出飞行轨迹，并内置一套画面调色面板。

它加载 MOV / MP4 视频及同名 `.srt` 字幕文件（在 DJI FLY 中开启「视频字幕」后随视频生成的遥测文件），支持播放、暂停与逐帧查看，可将暂停的画面导出为 JPG 或 PNG，并把经纬度、拍摄时间、相机参数写入照片元数据；也能把字幕里的坐标按时间码导出为 KML / GPX 轨迹，或直接叠加到在线地图上查看。

---

## 界面预览

深色主题：

![深色主题主界面](docs/main_window_dark.jpg)

浅色主题：

![浅色主题主界面](docs/main_window_light.jpg)

---

## 功能特性

### 视频加载与播放

- 支持 `.mov`、`.mp4`、`.m4v`、`.avi`、`.mkv`；支持多选添加、添加文件夹、拖放加入列表，以及「打开文件所在位置」。
- 播放 / 暂停 / 逐帧、进度条拖动、时间码显示，输出目录跟随当前选中文件。
- 提供 GPU 硬件解码（D3D11VA）与软件解码两种方式，界面可切换并实时显示实际生效的后端；GPU 不可用时自动回退到软件解码。
- 解码在独立线程中进行，预览按显示尺寸降采样，4K / 5.1K 播放不会阻塞界面。

### 抽帧导出

- 导出 JPG（质量 1–100）或 PNG（无损压缩，压缩级别 0–9）。

### 画面调色

![画面调色面板](docs/color_panel.jpg)

- 调色对话框分为 **基础 / HSL / 曲线** 三个页签，左侧实时预览，可在调色结果与原图之间对比。
- **基础**：LUT 导入与强度、色温、色调、饱和度、自然饱和度、亮度、对比度、高光、阴影、白色、黑色、光感、暗角。
- **HSL**：对红、橙、黄、绿、青、蓝、紫、洋红八个目标色分别调整色相、饱和度、明度，色带羽化重叠。
- **曲线**：亮度通道与 R / G / B 三通道曲线，单击加点、拖拽控制点、右键删点，按平滑样条采样成查找表。
- 支持导入 `.cube` 三维 LUT，悬停条目即可临时套用预览；调色参数可保存为预设并在下次调用，支持复制 / 粘贴与一键重置。
- 预览可在「高清原尺寸 / 清晰 / 流畅」三档画质间切换，导出时始终按原始分辨率输出。

### 界面与多语言

- 内置七种语言：中文、English、한국어、日本語、Español、Português、العربية（阿拉伯语自动切换为 RTL 布局）。
- 浅色 / 深色双主题，组件样式集中管理；应用限制为单实例运行。

---

## 解码方式与性能

「解码方式」下拉提供 自动（优先 GPU）/ GPU 硬件解码 / 软件解码，旁边的标签显示真实后端，例如 `FFMPEG · GPU (D3D11VA)`。

用真实素材 `DJI_0052.MOV`（HEVC 5120×2700、29.97 fps、1550 帧）实测：

| 模式 | 实际显示帧率 | 时间轴同步 | GUI 阻塞 |
| --- | --- | --- | --- |
| 自动 / GPU | 约 21 fps | 29 fps | 0.5 ms |
| 软件解码 | 约 6 fps | 18.7 fps | 0.28 ms |

GPU 硬解让真正送到屏幕的画面提升约 3.5 倍。5.1K HEVC 仍达不到满 30 fps，瓶颈是 OpenCV 必须把全分辨率帧转成 BGR 回传内存，这一步在单文件架构里无法绕过。导出时始终用软件解码读取原始分辨率帧，保证画质稳定。

## 从源码运行与构建

- 运行环境：Windows，Python 3.10+。
- 依赖：PySide6、opencv-python、numpy、piexif；打包使用 PyInstaller。

```bat
pip install PySide6 opencv-python numpy piexif pyinstaller
build.bat
```

`build.bat` 调用 PyInstaller 以 `--onefile --windowed` 打包，嵌入 `app.ico`，并排除 QtWebEngine / QML / Quick / tkinter。轨迹地图用 QPainter 自绘瓦片、QtNetwork 下载瓦片，不打包浏览器内核。`tools/fetch_wheels.py` 可下载离线 wheel，`tools/make_icon.py` 可重新生成图标。

源码运行：`python mov_gps_exporter.py`；测试与诊断脚本位于 `tests/` 目录。

## 项目结构

```
mov_gps_exporter.py   主窗口、播放线程、SRT 解析、EXIF 写入、抽帧与轨迹导出
coloring.py           调色管线：色彩 / 明度 / 效果 / HSL / 曲线 / LUT 采样
color_dialog.py       调色对话框：基础 / HSL / 曲线页签、LUT 库、预设与对比
track_export.py       KML / GPX 生成（仅标准库）
map_view.py           轨迹地图窗口（QPainter 自绘瓦片 + QtNetwork 下载，无浏览器内核）
dialogs.py            关于 / 语言 / 字幕帮助 / 信息等弹框
i18n.py               七语言词条
menu_icons.py         自绘矢量菜单图标
menubar_style.py      Qt6 菜单栏「图标 + 文字」样式修正
theme.py              浅色 / 深色双主题色板与全局 QSS
tests/                自检、GUI 冒烟测试、解码性能基准
tools/                图标生成与离线 wheel 下载脚本
docs/                 文档图片
```

## 已知限制

- 无音频播放（只处理视频画面）。
- 5.1K HEVC 播放已明显流畅，但仍低于源帧率，见上表。
- 轨迹地图需要联网加载在线底图；断网时底图空白，不影响抽帧、EXIF 与 KML / GPX 导出。
- 中文版权以 UTF-8 写入 EXIF，字节正确，但在旧版 Windows 照片属性面板中可能显示乱码。
- GPU 硬解依赖显卡驱动与编码格式；4K H.264 素材软硬解码均可跑满 25 fps。

---

© 2026 醉清风影视制作 · MIT License
