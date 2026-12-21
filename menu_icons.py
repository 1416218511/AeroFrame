# -*- coding: utf-8 -*-
"""菜单栏自绘小图标 (QPainter 生成, 不依赖外部图片或字体文件)。

风格与 app.ico / dialogs.link_icon 一致: 顶级栏目用彩色圆角底板 + 白色线稿,
菜单项用透明底 + 青蓝线稿, 语言项用两字母代码徽章。
每个 QIcon 内置 6 种尺寸, 菜单栏取 16px 时无需缩放、保持锐利。
"""
import os
import sys
from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import (
    QImage, QPainter, QPixmap, QIcon, QColor, QPen, QBrush, QFont, QPolygonF,
)
from PySide6.QtWidgets import QApplication


def _res(rel):
    """兼容源码运行与 PyInstaller 单文件运行的资源路径。"""
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


# 走位图 PNG 的图标(造型为多块弧形叠层, 矢量难以还原)
BITMAP_KINDS = {'ico_camera'}


def _dpr():
    inst = QApplication.instance()
    return inst.devicePixelRatio() if inst is not None else 1.0

INK = '#0b6e8f'        # 主色: 深青蓝
ACCENT = '#22B4C6'     # 强调色: 青蓝
WHITE = '#ffffff'

CATEGORY_COLORS = {
    'menu_file': '#0b6e8f',
    'menu_about': '#2b7a55',
    'menu_srt_help': '#0f7b8a',
    'menu_language': '#6b4fa0',
    'menu_donate': '#e2544b',
}

LANG_BADGES = {
    'en': 'EN', 'zh': 'ZH', 'ko': 'KO', 'ja': 'JA',
    'es': 'ES', 'pt': 'PT', 'ar': 'AR',
}

# 每种语言一个底色, 即使系统字体不支持字母也能区分
LANG_COLORS = {
    'en': '#0b6e8f', 'zh': '#c8453b', 'ko': '#6b4fa0', 'ja': '#d1685c',
    'es': '#d98a22', 'pt': '#2b7a55', 'ar': '#10868f',
}

SIZES = (16, 20, 24, 32, 48, 64)


def _rounded(p, color):
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(QColor(color)))
    p.drawRoundedRect(4, 4, 56, 56, 15, 15)


def _line(p, color, width, cap=Qt.RoundCap):
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(QColor(color), width, Qt.SolidLine, cap, Qt.RoundJoin))


OUTLINE_KINDS = ('out_lang', 'out_file', 'out_about', 'out_theme', 'ico_fullscreen', 'ico_compare')
VIEW_KINDS = ('ico_grid', 'ico_list')


def _render(kind, size, color=INK):
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setRenderHint(QPainter.TextAntialiasing, True)
    p.scale(size / 64.0, size / 64.0)

    if kind in OUTLINE_KINDS:
        if kind == 'out_lang':            # 地球线稿
            _line(p, color, 3.2)
            p.drawEllipse(13, 13, 38, 38)
            p.drawEllipse(24, 13, 16, 38)
            p.drawLine(13, 32, 51, 32)
            p.drawLine(17, 23, 47, 23)
            p.drawLine(17, 41, 47, 41)
        elif kind == 'out_file':          # 文件夹线稿
            _line(p, color, 4)
            p.drawRoundedRect(10, 18, 14, 7, 2, 2)
            p.drawRoundedRect(10, 23, 40, 29, 3, 3)
        elif kind == 'out_about':         # 信息圈线稿
            _line(p, color, 3.6)
            p.drawEllipse(14, 14, 36, 36)
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(color)))
            p.drawEllipse(29, 21, 6, 6)
            _line(p, color, 4.4)
            p.drawLine(32, 31, 32, 44)
        elif kind == 'out_theme':         # 新月线稿(外凸内凹, 两端收尖)
            _line(p, color, 3.4)
            p.drawArc(15, 14, 33, 36, 100 * 16, 220 * 16)
            p.drawArc(25, 18, 29, 28, -72 * 16, 144 * 16)
        elif kind == 'ico_fullscreen':       # 四角向外箭头(全屏)
            _line(p, color, 3.6)
            p.drawLine(14, 26, 14, 14)
            p.drawLine(14, 14, 26, 14)
            p.drawLine(50, 14, 50, 26)
            p.drawLine(38, 14, 50, 14)
            p.drawLine(14, 38, 14, 50)
            p.drawLine(14, 50, 26, 50)
            p.drawLine(50, 38, 50, 50)
            p.drawLine(38, 50, 50, 50)
        elif kind == 'ico_compare':          # A|B 前后对比(左右对半+中线)
            _line(p, color, 3.2)
            p.drawRoundedRect(9, 12, 46, 40, 5, 5)
            p.drawLine(32, 12, 32, 52)
            p.drawPolyline(QPolygonF([QPointF(15, 40), QPointF(22, 30), QPointF(29, 40)]))

    elif kind in CATEGORY_COLORS:
        _rounded(p, CATEGORY_COLORS[kind])
        if kind == 'menu_file':          # 文件夹
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(WHITE)))
            p.drawRoundedRect(12, 18, 16, 8, 2, 2)
            p.drawRoundedRect(12, 23, 40, 27, 4, 4)
            _line(p, CATEGORY_COLORS[kind], 3)
            p.drawLine(18, 38, 46, 38)
        elif kind == 'menu_about':       # 信息圆圈 i
            _line(p, WHITE, 3.6)
            p.drawEllipse(14, 14, 36, 36)
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(WHITE)))
            p.drawEllipse(29, 21, 6, 6)
            _line(p, WHITE, 4.4)
            p.drawLine(32, 31, 32, 44)
        elif kind == 'menu_language':    # 地球
            _line(p, WHITE, 3.2)
            p.drawEllipse(13, 13, 38, 38)
            _line(p, WHITE, 2.6)
            p.drawEllipse(24, 13, 16, 38)
            p.drawLine(13, 32, 51, 32)
            p.drawLine(17, 23, 47, 23)
            p.drawLine(17, 41, 47, 41)
        elif kind == 'menu_srt_help':    # 字幕屏幕
            _line(p, WHITE, 3.4)
            p.drawRoundedRect(12, 16, 40, 32, 4, 4)
            _line(p, WHITE, 3)
            p.drawLine(18, 27, 46, 27)
            p.drawLine(18, 35, 46, 35)
            p.drawLine(18, 43, 36, 43)
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(ACCENT)))
            p.drawEllipse(43, 39, 10, 10)
        elif kind == 'menu_donate':      # 爱心
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(WHITE)))
            p.drawEllipse(18, 19, 16, 16)
            p.drawEllipse(30, 19, 16, 16)
            p.drawPolygon(QPolygonF([QPointF(16, 30), QPointF(48, 30),
                                     QPointF(32, 50)]))

    elif kind.startswith('lang_'):       # 语言代码徽章
        code = kind[5:]
        _rounded(p, LANG_COLORS.get(code, INK))
        f = QFont('Segoe UI')
        f.setPixelSize(24)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor(WHITE))
        p.drawText(4, 4, 56, 56, Qt.AlignCenter, LANG_BADGES.get(code, code.upper()))

    elif kind == 'act_add_files':        # 文档 + 加号
        _line(p, INK, 4)
        p.drawRoundedRect(9, 12, 30, 40, 3, 3)
        p.drawLine(16, 25, 32, 25)
        p.drawLine(16, 34, 32, 34)
        p.drawLine(16, 43, 27, 43)
        _line(p, ACCENT, 5)
        p.drawLine(47, 15, 47, 33)
        p.drawLine(38, 24, 56, 24)
    elif kind == 'act_add_folder':       # 文件夹 + 加号
        _line(p, INK, 4)
        p.drawRoundedRect(9, 18, 14, 7, 2, 2)
        p.drawRoundedRect(9, 23, 38, 29, 3, 3)
        _line(p, ACCENT, 5)
        p.drawLine(47, 12, 47, 30)
        p.drawLine(38, 21, 56, 21)
    elif kind == 'act_exit':             # 退出箭头
        _line(p, INK, 4)
        p.drawLine(20, 15, 20, 50)
        p.drawLine(20, 20, 42, 20)
        p.drawLine(20, 45, 42, 45)
        p.drawLine(32, 32, 52, 32)
        p.drawLine(44, 24, 52, 32)
        p.drawLine(44, 40, 52, 32)
    elif kind == 'act_author':           # 人像
        _line(p, INK, 4)
        p.drawEllipse(23, 13, 18, 18)
        p.drawArc(12, 33, 40, 30, 0, 180 * 16)
    elif kind == 'act_software':         # 功能清单(三个勾选项)
        _line(p, INK, 4)
        p.drawRoundedRect(10, 8, 40, 48, 4, 4)
        for y in (21, 32, 43):
            _line(p, ACCENT, 3.4)
            p.drawPolyline(QPolygonF([QPointF(17, y), QPointF(21, y + 4),
                                      QPointF(28, y - 4)]))
            _line(p, INK, 2.6)
            p.drawLine(32, y, 44, y)
    elif kind == 'act_export_track':     # 轨迹折线 + 定位针
        _line(p, INK, 3.6)
        p.drawPolyline(QPolygonF([QPointF(9, 48), QPointF(21, 33),
                                  QPointF(33, 41), QPointF(47, 23)]))
        for x, y in ((9, 48), (21, 33), (33, 41)):
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(WHITE)))
            p.drawEllipse(x - 3.6, y - 3.6, 7.2, 7.2)
            _line(p, INK, 2.2)
            p.drawEllipse(x - 3.6, y - 3.6, 7.2, 7.2)
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor(ACCENT)))
        p.drawEllipse(41, 9, 16, 16)
        p.drawPolygon(QPolygonF([QPointF(44, 20), QPointF(54, 20),
                                 QPointF(49, 31)]))
        p.setBrush(QBrush(QColor(WHITE)))
        p.drawEllipse(46, 14, 6, 6)
    elif kind == 'act_view_map':         # 折叠地图 + 定位点
        _line(p, INK, 3.4)
        p.drawPolyline(QPolygonF([QPointF(8, 17), QPointF(23, 12),
                                  QPointF(41, 18), QPointF(56, 13),
                                  QPointF(56, 48), QPointF(41, 53),
                                  QPointF(23, 47), QPointF(8, 52),
                                  QPointF(8, 17)]))
        p.drawLine(23, 12, 23, 47)
        p.drawLine(41, 18, 41, 53)
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor(ACCENT)))
        p.drawEllipse(26, 24, 12, 12)
        p.drawPolygon(QPolygonF([QPointF(28, 33), QPointF(36, 33),
                                 QPointF(32, 42)]))
        p.setBrush(QBrush(QColor(WHITE)))
        p.drawEllipse(30, 28, 4, 4)
    elif kind == 'act_switch_lang':      # 循环箭头
        _line(p, INK, 4.5)
        p.drawArc(12, 12, 40, 40, 40 * 16, 260 * 16)
        p.drawLine(12, 27, 12, 15)
        p.drawLine(4, 19, 12, 15)
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor(ACCENT)))
        p.drawEllipse(41, 40, 12, 12)
    elif kind == 'list_remove':          # 垃圾桶
        _line(p, INK, 4)
        p.drawLine(14, 20, 50, 20)
        p.drawPolyline(QPolygonF([QPointF(25, 20), QPointF(27, 13),
                                  QPointF(37, 13), QPointF(39, 20)]))
        p.drawRoundedRect(19, 20, 26, 32, 3, 3)
        p.drawLine(27, 28, 27, 44)
        p.drawLine(37, 28, 37, 44)
    elif kind == 'btn_clear':            # 列表 + 删除斜线
        _line(p, INK, 4)
        p.drawLine(16, 20, 46, 20)
        p.drawLine(16, 32, 46, 32)
        p.drawLine(16, 44, 46, 44)
        _line(p, ACCENT, 5)
        p.drawLine(14, 50, 50, 14)
    elif kind == 'ico_search':           # 放大镜
        _line(p, INK, 4)
        p.drawEllipse(15, 15, 24, 24)
        p.drawLine(36, 36, 49, 49)
    elif kind == 'ico_play':             # 播放三角
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor(WHITE)))
        p.drawPolygon(QPolygonF([QPointF(22, 16), QPointF(22, 48), QPointF(48, 32)]))
    elif kind == 'ico_prev':             # 上一曲/快退
        _line(p, INK, 4)
        p.drawPolygon(QPolygonF([QPointF(44, 16), QPointF(26, 32), QPointF(44, 48)]))
        p.drawLine(18, 16, 18, 48)
    elif kind == 'ico_next':             # 下一曲/快进
        _line(p, INK, 4)
        p.drawPolygon(QPolygonF([QPointF(20, 16), QPointF(38, 32), QPointF(20, 48)]))
        p.drawLine(46, 16, 46, 48)
    elif kind == 'ico_pause':            # 暂停双竖线
        _line(p, WHITE, 4.4)
        p.drawLine(24, 18, 24, 46)
        p.drawLine(40, 18, 40, 46)
    elif kind == 'ico_plus':             # 加号
        _line(p, INK, 5)
        p.drawLine(20, 32, 44, 32)
        p.drawLine(32, 20, 32, 44)
    elif kind == 'ico_map_pin':          # 定位针(青蓝线稿)
        _line(p, INK, 3.4)
        p.drawEllipse(20, 12, 24, 24)
        p.drawPolygon(QPolygonF([QPointF(24, 32), QPointF(40, 32), QPointF(32, 52)]))
        p.drawEllipse(27, 19, 10, 10)
    elif kind == 'ico_folder':           # 文件夹
        _line(p, INK, 4)
        p.drawRoundedRect(10, 18, 14, 7, 2, 2)
        p.drawRoundedRect(10, 23, 40, 29, 3, 3)
    elif kind == 'ico_camera':           # 相机
        _line(p, INK, 3.6)
        p.drawRoundedRect(10, 20, 44, 30, 5, 5)
        p.drawRoundedRect(22, 14, 16, 8, 2, 2)
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor(ACCENT)))
        p.drawEllipse(26, 27, 12, 12)
    elif kind == 'ico_globe':            # 经纬地球
        _line(p, INK, 3.2)
        p.drawEllipse(13, 13, 38, 38)
        p.drawEllipse(24, 13, 16, 38)
        p.drawLine(13, 32, 51, 32)
    elif kind == 'ico_person':           # 人像
        _line(p, INK, 4)
        p.drawEllipse(23, 13, 18, 18)
        p.drawArc(12, 33, 40, 30, 0, 180 * 16)
    elif kind == 'ico_compass':          # 指南针
        _line(p, INK, 3.4)
        p.drawEllipse(13, 13, 38, 38)
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor(ACCENT)))
        p.drawPolygon(QPolygonF([QPointF(32, 18), QPointF(38, 32), QPointF(32, 46),
                                 QPointF(26, 32)]))
    elif kind == 'ico_clock':            # 快门/时钟
        _line(p, INK, 3.4)
        p.drawEllipse(14, 14, 36, 36)
        p.drawLine(32, 32, 32, 22)
        p.drawLine(32, 32, 40, 36)
    elif kind == 'ico_aperture':         # 光圈/ISO
        _line(p, INK, 3)
        for ang in (0, 60, 120, 180, 240, 300):
            import math
            x = 32 + 13 * math.cos(math.radians(ang))
            y = 32 + 13 * math.sin(math.radians(ang))
            p.drawLine(32, 32, x, y)
        p.drawEllipse(26, 26, 12, 12)
    elif kind == 'ico_ruler':            # 焦距标尺
        _line(p, INK, 3.6)
        p.drawRoundedRect(10, 24, 44, 16, 3, 3)
        for x in (18, 26, 34, 42):
            p.drawLine(x, 24, x, 30)
    elif kind == 'ico_mountain':          # 山峰(绝对高度)
        _line(p, INK, 3.4)
        p.drawPolyline(QPolygonF([QPointF(8, 48), QPointF(21, 27), QPointF(32, 40),
                                  QPointF(40, 29), QPointF(56, 48)]))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor(ACCENT)))
        p.drawEllipse(36, 25, 8, 8)
    elif kind == 'ico_track':            # 轨迹折线
        _line(p, INK, 3.6)
        p.drawPolyline(QPolygonF([QPointF(9, 48), QPointF(21, 33),
                                  QPointF(33, 41), QPointF(47, 23)]))
        for x, y in ((9, 48), (21, 33), (33, 41)):
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(WHITE)))
            p.drawEllipse(x - 3.6, y - 3.6, 7.2, 7.2)
            _line(p, INK, 2.2)
            p.drawEllipse(x - 3.6, y - 3.6, 7.2, 7.2)
    elif kind == 'ico_palette':          # 色轮(专业调色符号)
        # 三块扇区点缀(交替半透明青蓝), 外环与辐条后画压边
        p.setPen(Qt.NoPen)
        c1 = QColor(ACCENT); c1.setAlpha(80)
        c2 = QColor(ACCENT); c2.setAlpha(42)
        p.setBrush(QBrush(c1))
        p.drawPie(6, 6, 52, 52, 270 * 16, 120 * 16)
        p.setBrush(QBrush(c2))
        p.drawPie(6, 6, 52, 52, 30 * 16, 120 * 16)
        # 外环
        _line(p, INK, 3.4)
        p.drawEllipse(6, 6, 52, 52)
        # 辐条: 上 / 右下 / 左下
        _line(p, INK, 3)
        p.drawLine(32, 32, 32, 9)
        p.drawLine(32, 32, 52, 44)
        p.drawLine(32, 32, 12, 44)
        # 中心孔
        p.setPen(QPen(QColor(INK), 3.2))
        p.setBrush(QBrush(QColor(WHITE)))
        p.drawEllipse(23.5, 23.5, 17, 17)
    elif kind == 'ico_copy':             # 复制: 双文档叠层
        _line(p, INK, 4)
        p.drawRoundedRect(20, 12, 27, 33, 3, 3)   # 后层文档
        p.drawRoundedRect(10, 21, 27, 32, 3, 3)   # 前层文档
        _line(p, INK, 2.6)
        p.drawLine(17, 30, 30, 30)
        p.drawLine(17, 38, 30, 38)
    elif kind == 'ico_paste':            # 粘贴: 剪贴板 + 纸张
        _line(p, INK, 4)
        p.drawRoundedRect(16, 18, 32, 34, 3, 3)   # 板
        p.drawRoundedRect(26, 12, 12, 8, 2, 2)     # 顶部夹子
        _line(p, INK, 2.6)
        p.drawLine(23, 29, 41, 29)
        p.drawLine(23, 37, 41, 37)
        p.drawLine(23, 45, 35, 45)
    elif kind == 'ico_reset':            # 重置: 逆时针回退箭头
        _line(p, INK, 4)
        p.drawArc(16, 16, 32, 32, 40 * 16, 280 * 16)
        p.drawPolyline(QPolygonF([QPointF(15, 32), QPointF(25, 25),
                                  QPointF(25, 39)]))
    elif kind == 'ico_grid':             # 四宫格(网格视图)
        _line(p, color, 3.4)
        for gx in (12, 35):
            for gy in (12, 35):
                p.drawRoundedRect(gx, gy, 17, 17, 4, 4)
    elif kind == 'ico_list':             # 三横线(列表视图)
        _line(p, color, 3.6)
        for gy in (17, 32, 47):
            p.drawLine(13, gy, 51, gy)

    p.end()
    return img


def menu_icon(kind, color=None):
    """返回带多尺寸 pixmap 的 QIcon; 未知 kind 返回空图标。

    color 仅用于单色线稿(OUTLINE_KINDS), 缺省回退主色青蓝。
    """
    icon = QIcon()
    _builtin = ('act_add_files', 'act_add_folder', 'act_exit', 'act_author',
                'act_software', 'act_switch_lang', 'act_export_track',
                'act_view_map', 'list_remove', 'btn_clear',
                'ico_search', 'ico_plus', 'ico_map_pin', 'ico_folder',
                'ico_camera', 'ico_globe', 'ico_person', 'ico_compass',
                'ico_clock', 'ico_aperture', 'ico_ruler', 'ico_mountain', 'ico_track',
                'ico_grid', 'ico_list',
                'ico_play', 'ico_prev', 'ico_next', 'ico_pause',
                'ico_palette', 'ico_copy', 'ico_paste', 'ico_reset')
    dpr = _dpr()

    def _add(s, col):
        pm = QPixmap.fromImage(_render(kind, round(s * dpr), col))
        pm.setDevicePixelRatio(dpr)
        icon.addPixmap(pm)

    if kind in BITMAP_KINDS:
        res = _res('placeholder_tri.png')
        if os.path.isfile(res):
            pm0 = QPixmap(res)
            if not pm0.isNull():
                for s in SIZES:
                    pm = pm0.scaled(round(s * dpr), round(s * dpr),
                                     Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    pm.setDevicePixelRatio(dpr)
                    icon.addPixmap(pm)
                return icon
        # 图片缺失时回退到下面的自绘线稿, 保证不出现空白图标

    if kind in OUTLINE_KINDS or kind in VIEW_KINDS:
        col = color or INK
        for s in SIZES:
            _add(s, col)
    elif kind in CATEGORY_COLORS or kind.startswith('lang_') or kind in _builtin:
        for s in SIZES:
            _add(s, INK)
    return icon


CATEGORY_KINDS = tuple(CATEGORY_COLORS)
