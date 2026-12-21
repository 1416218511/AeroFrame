# -*- coding: utf-8 -*-
"""统一 UI 主题：浅色专业风 / 深色科技风两套色板 + 全局 QSS。

品牌色系: 深蓝 #13314E 作底板层次, 主强调色为青绿→青蓝渐变(#34D5CC → #27BCD9)。
组件样式集中在此, 主窗口与对话框通过 apply_theme() 应用, 不再散落内联样式。
"""
import os
import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette, QColor, QFont
from PySide6.QtWidgets import QApplication, QWidget


def _res(rel: str) -> str:
    """兼容源码运行与 PyInstaller 单文件运行的资源绝对路径(QSS url 用正斜杠)。"""
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel).replace('\\', '/')


LIGHT = "light"
DARK = "dark"

# ---- 色板 ----
PALETTES = {
    LIGHT: {
        "bg": "#F4F7FA",
        "card": "#FFFFFF",
        "card_alt": "#F7FAFC",
        "input": "#FFFFFF",
        "border": "#DCE6EE",
        "border_strong": "#C4D4E0",
        "text": "#1F2D3D",
        "text_sub": "#6B7C8C",
        "primary": "#13314E",
        "primary_hover": "#1D4266",
        "primary_press": "#0E273D",
        "accent": "#22B4C6",
        "accent_hover": "#1DA3B6",
        "accent_soft": "#E1F4F3",
        "grad_start": "#34D5CC",
        "grad_end": "#27BCD9",
        "cell_line": "rgba(34,180,198,.35)",
        "orange": "#22B4C6",
        "ok": "#2B7A55",
        "danger": "#C0504D",
        "track": "#1B2A38",
        "slider_groove": "#D3DEE7",
        "menu_bg": "#FFFFFF",
        "sel": "#DCEEF7",
        "chip": "#E3F1F8",
        "chip_text": "#13688A",
        "video_bg": "#10181F",
    },
    DARK: {
        "bg": "#101A23",
        "card": "#172633",
        "card_alt": "#111D27",
        "input": "#111D27",
        "border": "#2E4658",
        "border_strong": "#3D5A70",
        "text": "#E8F0F6",
        "text_sub": "#9DB2C2",
        "primary": "#13314E",
        "primary_hover": "#1D4266",
        "primary_press": "#0E273D",
        "accent": "#35C2D4",
        "accent_hover": "#3CCBDA",
        "accent_soft": "#152C34",
        "grad_start": "#34D5CC",
        "grad_end": "#27BCD9",
        "cell_line": "rgba(127,211,224,.28)",
        "orange": "#35C2D4",
        "ok": "#4FB383",
        "danger": "#E07A76",
        "track": "#0C151D",
        "slider_groove": "#2E4658",
        "menu_bg": "#172633",
        "sel": "#2A465A",
        "chip": "#243D4E",
        "chip_text": "#7FCBE6",
        "video_bg": "#0C1218",
    },
}


def _qss(c: dict) -> str:
    """根据色板生成全局样式表。"""
    return f"""
    QWidget {{
        color: {c['text']};
        font-size: 13px;
    }}
    QMainWindow, QDialog {{
        background: {c['bg']};
    }}

    /* ---- 分组卡片 ---- */
    QGroupBox {{
        background: {c['card']};
        border: 1px solid {c['border']};
        border-radius: 10px;
        margin-top: 8px;
        padding: 16px 12px 10px 12px;
        font-weight: 600;
    }}
    QGroupBox::title {{
        subcontrol-origin: margin;
        top: 2px;
        left: 12px;
        padding: 0 6px;
        color: {c['text']};
    }}

    /* ---- 输入控件 ---- */
    QLineEdit, QComboBox, QSpinBox {{
        background: {c['input']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 6px 10px;
        min-height: 22px;
        selection-background-color: {c['accent_soft']};
    }}
    QLineEdit:focus, QComboBox:focus {{
        border: 1px solid {c['accent']};
    }}
    QLineEdit:read-only {{
        background: {c['card_alt']};
        color: {c['text_sub']};
    }}
    QComboBox QLineEdit {{
        background: {c['input']};
        border: none;
        border-radius: 6px;
        padding: 0 4px;
        selection-background-color: {c['accent_soft']};
        color: {c['text']};
    }}
    QComboBox::drop-down {{
        border: none;
        width: 22px;
    }}
    QComboBox::down-arrow {{
        image: url({_res('arrow_down.png')});
        width: 10px;
        height: 10px;
    }}
    QComboBox QAbstractItemView {{
        background: {c['menu_bg']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 4px;
        selection-background-color: {c['sel']};
    }}

    /* ---- 按钮 ---- */
    QPushButton {{
        background: {c['card_alt']};
        border: 1px solid {c['border_strong']};
        border-radius: 8px;
        padding: 7px 14px;
        min-height: 22px;
        color: {c['text']};
    }}
    QPushButton:hover {{
        background: {c['accent_soft']};
        border-color: {c['accent']};
    }}
    QPushButton:pressed {{
        background: {c['sel']};
    }}
    QPushButton:disabled {{
        color: {c['text_sub']};
        background: {c['card_alt']};
        border-color: {c['border']};
    }}
    QPushButton[primary="true"] {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {c['grad_start']}, stop:1 {c['grad_end']});
        border: 1px solid {c['grad_end']};
        color: #FFFFFF;
        font-weight: 600;
    }}
    QPushButton[primary="true"]:hover {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 #3DDECF, stop:1 #2FC9E7);
        border-color: {c['accent_hover']};
    }}
    QPushButton[primary="true"]:pressed {{
        background: {c['primary_press']};
    }}
    QPushButton[accent="true"] {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 {c['grad_start']}, stop:1 {c['grad_end']});
        border: 1px solid {c['grad_end']};
        color: #FFFFFF;
        font-weight: 600;
    }}
    QPushButton[accent="true"]:hover {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
            stop:0 #3DDECF, stop:1 #2FC9E7);
        border-color: {c['accent_hover']};
    }}

    /* ---- 列表 ---- */
    QListWidget {{
        background: {c['input']};
        border: 1px solid {c['border']};
        border-radius: 10px;
        padding: 4px;
        outline: none;
    }}
    QListWidget::item {{
        border-radius: 8px;
        padding: 8px 10px;
        margin: 2px 0;
    }}
    QListWidget::item:selected {{
        background: {c['sel']};
        color: {c['text']};
    }}
    QListWidget::item:hover {{
        background: {c['accent_soft']};
    }}

    /* ---- 滑块 ---- */
    QSlider::groove:horizontal {{
        height: 6px;
        border-radius: 3px;
        background: {c['slider_groove']};
    }}
    QSlider::sub-page:horizontal {{
        height: 6px;
        border-radius: 3px;
        background: {c['accent']};
    }}
    QSlider::handle:horizontal {{
        width: 16px;
        height: 16px;
        margin: -6px 0;
        border-radius: 8px;
        background: #FFFFFF;
        border: 2px solid {c['accent']};
    }}

    /* ---- 复选框 ---- */
    QCheckBox {{
        spacing: 8px;
    }}
    QCheckBox::indicator {{
        width: 16px;
        height: 16px;
        border-radius: 4px;
        border: 1px solid {c['border_strong']};
        background: {c['input']};
    }}
    QCheckBox::indicator:checked {{
        background: transparent;
        border-color: {c['accent']};
        image: url({_res('check.png')});
    }}

    /* ---- 菜单 / 状态栏 ---- */
    QMenuBar {{
        background: transparent;
        border: none;
        padding: 0;
        max-height: 0;
        min-height: 0;
    }}
    QMenu {{
        background: {c['menu_bg']};
        border: 1px solid {c['border']};
        border-radius: 10px;
        padding: 6px;
    }}
    QMenu::item {{
        padding: 7px 24px 7px 12px;
        border-radius: 6px;
    }}
    QMenu::item:selected {{
        background: {c['sel']};
    }}
    QStatusBar {{
        background: transparent;
        border-top: none;
        color: {c['text_sub']};
        padding: 2px 4px;
    }}
    QStatusBar::size-grip {{
        image: none;
        width: 0;
        height: 0;
    }}

    /* ---- 标签辅助色 ---- */
    QLabel[subtle="true"] {{ color: {c['text_sub']}; font-size: 12px; }}
    QLabel[hint="true"] {{ color: {c['text_sub']}; font-size: 11px; }}
    QLabel[accent_text="true"] {{ color: {c['accent']}; }}
    QLabel[ok_text="true"] {{ color: {c['ok']}; }}
    QLabel[mono="true"] {{ font-family: Consolas, monospace; }}

    /* ---- 进度条 ---- */
    QProgressBar {{
        background: {c['slider_groove']};
        border: none;
        border-radius: 6px;
        height: 10px;
        text-align: center;
    }}
    QProgressBar::chunk {{
        background: {c['accent']};
        border-radius: 6px;
    }}

    /* ---- 顶部小标签块(MOV/MP4 · SRT) 青蓝软底, 无描边 ---- */
    QLabel[tag="true"] {{
        background: {c['accent_soft']};
        border: 1px solid transparent;
        border-radius: 8px;
        padding: 7px 12px;
        color: {c['chip_text']};
        font-size: 12px;
        font-weight: 600;
    }}

    /* ---- 卡片标题(图标+文字) ---- */
    QLabel[card_title="true"] {{
        font-size: 14px; font-weight: 700; color: {c['text']};
    }}

    /* ---- 信息条字段(版本3: 图标左, 标签小字在上, 数值加粗在下) ---- */
    QLabel[info_label="true"] {{ color: {c['text_sub']}; font-size: 11px; font-weight: 400; }}
    QLabel[info_value="true"] {{ color: {c['text']}; font-size: 14px; font-weight: 700; }}
    QLabel[info_icon="true"] {{ color: {c['accent']}; }}

    /* ---- 文件导入条 / 参数信息卡片 ---- */
    QFrame#fileBox {{ background: {c['card']}; border: 1px solid {c['border']};
        border-radius: 10px; }}
    QFrame#infoCard {{ background: {c['accent_soft']}; border: 1px solid {c['border']};
        border-radius: 12px; }}
    /* 参数条格: 均分, 格间淡青竖线(独立分隔线部件, QFrame 单边边框不渲染) */
    QFrame#infoSep {{ background: {c['cell_line']}; }}
    QPushButton[browse="true"] {{ padding: 6px 10px; min-height: 22px; }}
    /* 顶栏右侧工具按钮: 图标+文字并排, 无框透明, 悬停仅浅底色, 不描边 */
    QToolButton[tool="true"] {{
        background: transparent;
        border: none;
        padding: 8px 12px;
        border-radius: 8px;
        font-size: 15px;
        color: {c['text']};
        spacing: 8px;
    }}
    QToolButton[tool="true"]:hover {{ background: {c['accent_soft']}; color: {c['accent']}; }}
    QToolButton[tool="true"]:pressed {{ background: {c['sel']}; }}
    QToolButton[tool="true"]::menu-indicator {{ image: none; width: 0; height: 0; }}

    /* 自绘顶栏与窗口控制按钮 */
    QWidget#titleBar {{ background: transparent; }}
    QWidget#centralRoot {{
        background: {c['card']};
        border: 1px solid {c['border']};
        border-radius: 14px;
    }}
    QToolButton[winbtn="true"] {{
        background: transparent;
        border: none;
        border-radius: 8px;
        min-width: 38px;
        min-height: 32px;
        font-size: 14px;
        color: {c['text']};
    }}
    QToolButton[winbtn="true"]:hover {{ background: {c['accent_soft']}; color: {c['text']}; }}
    QToolButton[winbtn="close"]:hover {{ background: #E07A76; color: #FFFFFF; }}
    QLabel[status_ok="true"] {{ background: {c['accent_soft']}; color: {c['ok']};
        border-radius: 6px; padding: 2px 8px; font-size: 11px; font-weight: 600; }}
    QLabel[status_idle="true"] {{ background: {c['card_alt']}; color: {c['text_sub']};
        border-radius: 6px; padding: 2px 8px; font-size: 11px; }}

    /* ---- 素材列表卡片 ---- */
    QListWidget {{ spacing: 6px; }}
    QListWidget::item {{
        border-radius: 10px;
        padding: 0;
        margin: 4px 0;
        background: transparent;
        border: 1px solid transparent;
    }}

    /* ---- 列表/网格视图切换按钮组 ---- */
    QWidget#viewSwitch {{
        background: {c['input']};
        border: 1px solid {c['border']};
        border-radius: 9px;
    }}
    QToolButton[view="true"] {{
        background: transparent;
        border: none;
        border-radius: 7px;
        padding: 5px;
        color: {c['text_sub']};
    }}
    QToolButton[view="true"]:checked {{
        background: {c['accent_soft']};
        color: {c['accent']};
    }}
    QToolButton[view="true"]:hover {{ background: {c['accent_soft']}; }}
    """


def palette_for(theme: str) -> QPalette:
    c = PALETTES[theme]
    pal = QPalette()
    pal.setColor(QPalette.Window, QColor(c["bg"]))
    pal.setColor(QPalette.WindowText, QColor(c["text"]))
    pal.setColor(QPalette.Base, QColor(c["input"]))
    pal.setColor(QPalette.AlternateBase, QColor(c["card_alt"]))
    pal.setColor(QPalette.Text, QColor(c["text"]))
    pal.setColor(QPalette.BrightText, QColor(c["text"]))
    pal.setColor(QPalette.Button, QColor(c["card"]))
    pal.setColor(QPalette.ButtonText, QColor(c["text"]))
    pal.setColor(QPalette.Highlight, QColor(c["accent"]))
    pal.setColor(QPalette.HighlightedText, QColor("#FFFFFF"))
    pal.setColor(QPalette.ToolTipBase, QColor(c["card"]))
    pal.setColor(QPalette.ToolTipText, QColor(c["text"]))
    return pal


def _default_font() -> QFont:
    """设置常见中文字体族; 实际由 Qt 按系统已装字体回退。

    不在运行时枚举 FontDatabase(离屏/精简环境枚举可能崩溃),
    直接给一个覆盖 Windows 常见中文字体的族名即可。
    """
    f = QFont("Microsoft YaHei UI, Microsoft YaHei, SimHei, Segoe UI, Arial")
    f.setPointSize(10)
    return f


def apply_theme(app: QApplication, theme: str) -> None:
    if theme not in PALETTES:
        theme = LIGHT
    app.setPalette(palette_for(theme))
    app.setFont(_default_font())
    app.setStyleSheet(_qss(PALETTES[theme]))


def colors(theme: str) -> dict:
    return PALETTES[theme if theme in PALETTES else LIGHT]


def current_theme() -> str:
    """读取应用当前保存的主题(主窗口 QSettings 与之一致)。"""
    from PySide6.QtCore import QSettings
    s = QSettings("WorkBuddy", "DJI MOV-TO-PIC EXPORT")
    t = s.value("theme", LIGHT)
    return t if t in PALETTES else LIGHT


def dialog_qss(theme: str) -> str:
    """对话框(弹窗)专用 QSS, 随浅色/深色主题切换。

    覆盖对象命名与 dialogs.py 中 setObjectName 的控件一一对应;
    通用按钮/输入框已由全局 QSS 接管, 这里只补充标题/分区/提示等专属样式。
    """
    c = colors(theme)
    return f"""
    QDialog {{ background: {c['card']}; }}
    QLabel#title {{ color: {c['text']}; font-size: 20px; font-weight: bold; }}
    QLabel#subtitle {{ color: {c['text_sub']}; font-size: 12px; }}
    QLabel#section {{ color: {c['text']}; font-size: 13px; font-weight: bold; }}
    QLabel#tip {{ color: #8a5a10; background: #fff6e8; border: 1px solid #ffd9a3;
                 border-radius: 6px; padding: 10px; font-size: 12px; }}
    QLabel#key {{ color: {c['text_sub']}; font-size: 12px; }}
    QLabel#value {{ color: {c['accent']}; font-size: 13px; }}
    QLabel#authorval {{ color: {c['text']}; font-size: 13px; }}
    QPushButton#ghost {{ background: {c['card_alt']}; color: {c['text']}; }}
    QPushButton#ghost:hover {{ background: {c['accent_soft']}; }}
    QRadioButton {{ font-size: 13px; padding: 4px; }}
    QFrame#line {{ background: {c['border']}; }}
    QLabel#qrsection {{ color: {c['text']}; font-size: 14px; font-weight: bold; }}
    QLabel#qrsub {{ color: {c['text_sub']}; font-size: 11px; }}
    QLabel#stepno {{ background: {c['accent']}; color: #ffffff; border-radius: 13px;
                    font-size: 13px; font-weight: bold; }}
    QLabel#steptext {{ color: {c['text']}; font-size: 13px; }}
    QFrame#featcard {{ background: {c['card_alt']}; border: 1px solid {c['border']};
                    border-radius: 12px; }}
    QLabel#cardnum {{ background: {c['accent_soft']}; color: {c['accent']};
                    border-radius: 8px; font-size: 12px; font-weight: bold; }}
    QLabel#cardtitle {{ color: {c['text']}; font-size: 13px; font-weight: bold; }}
    QLabel#carddesc {{ color: {c['text_sub']}; font-size: 11.5px; }}
    QLabel#imgcap {{ color: {c['text_sub']}; font-size: 11px; }}
    QLabel#whyhead {{ color: {c['text']}; font-size: 14px; font-weight: bold; }}
    QLabel#whytext {{ color: {c['text']}; font-size: 12px; background: {c['card_alt']};
                     border: 1px solid {c['border']}; border-radius: 8px; padding: 12px; }}
    QLabel#qrimage, QLabel#helpimage {{ background: {c['input']};
                     border: 1px solid {c['border']}; border-radius: 8px; }}
    """


def map_overlay_btn(theme: str) -> str:
    """地图浮层按钮(返回正常模式 / 退出全屏)样式, 随主题适配。"""
    c = colors(theme)
    return (f"QPushButton {{ background:{c['card']}; color:{c['primary']};"
            f" border:1px solid {c['border_strong']}; border-radius:6px;"
            f" padding:4px 10px; font-size:12px; font-weight:600; }}"
            f"QPushButton:hover {{ background:{c['accent_soft']};"
            f" border-color:{c['accent']}; }}")


def map_panel_bg(theme: str) -> str:
    """地图全屏时浮层播放控制条背景。"""
    c = colors(theme)
    return (f"#mapPlayPanel {{ background:{c['card']};"
            f" border:1px solid {c['border_strong']}; border-radius:8px; }}")


def map_list_qss(theme: str) -> str:
    """地图底部轨迹列表样式。"""
    c = colors(theme)
    return (f"QListWidget{{font-size:13px; border:1px solid {c['border']};"
            f" border-radius:8px; background:{c['input']};}}"
            f" QListWidget::item{{padding:3px 4px; border-radius:6px;}}"
            f" QListWidget::item:selected{{background:{c['sel']}; color:{c['text']};}}")


def video_label_style(theme: str, fullscreen: bool = False) -> str:
    """播放画面区样式: 浅色用浅底融入界面, 深色留黑背景; 全屏一律纯黑。"""
    c = colors(theme)
    if fullscreen:
        return "background:#000; color:#888; border:none;"
    if theme == LIGHT:
        return (f"background:{c['card_alt']}; color:{c['text_sub']}; "
                f"border:1px solid {c['border_strong']}; border-radius:12px;")
    return (f"background:{c['video_bg']}; color:#8A9AAB; border:1px solid {c['border_strong']};"
            "border-radius:12px;")
