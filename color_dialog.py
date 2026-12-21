# -*- coding: utf-8 -*-
"""二级「画面调色」对话框 (剪映 PC 风四页签: 基础 / HSL / 曲线 / 色轮)。

左: 实时预览(调色后 / 原图对比); 右: 页签控制列。
对话框只负责交互与参数收集, 实际像素处理在 coloring.apply_color。
配色 / 控件样式 / 字号对齐剪映 PC 版调色面板参考截图。
"""
import json
import os
import threading

import cv2
import numpy as np
from PySide6.QtCore import Qt, QPoint, QPointF, QTimer, Signal, QRectF, QSize, QSettings, QEvent
from PySide6.QtGui import (
    QImage, QPainter, QColor, QPen, QBrush, QPixmap, QPolygonF, QLinearGradient,
    QIntValidator, QPalette, QIcon,
)
from PySide6.QtWidgets import (
    QDialog, QWidget, QLabel, QPushButton, QSlider, QVBoxLayout, QHBoxLayout,
    QGridLayout, QFrame, QScrollArea, QFileDialog, QButtonGroup,
    QMessageBox, QComboBox, QTabWidget,
    QLineEdit, QSizePolicy, QSplitter, QToolButton, QApplication,
)

from i18n import T
import coloring

# 滑块参数键 -> 词条键
KEY2I18N = {
    'temp': 'col_temp', 'tint': 'col_tint', 'saturation': 'col_sat',
    'vibrance': 'col_vib', 'brightness': 'col_bright',
    'contrast': 'col_contrast', 'highlights': 'col_hi', 'shadows': 'col_sh',
    'whites': 'col_white', 'blacks': 'col_black', 'light_sense': 'col_light_sense',
    'vignette': 'eff_vignette',
}

HSL_KEY2I18N = {'h': 'hsl_hue', 's': 'hsl_sat', 'l': 'hsl_lum'}
HSL_COLOR_KEYS = coloring.HSL_COLORS
HSL_NAME_I18N = {
    'red': 'hsl_red', 'orange': 'hsl_orange', 'yellow': 'hsl_yellow',
    'green': 'hsl_green', 'cyan': 'hsl_cyan', 'blue': 'hsl_blue',
    'purple': 'hsl_purple', 'magenta': 'hsl_magenta',
}
CHANNEL_LABEL = {'luma': 'L', 'r': 'R', 'g': 'G', 'b': 'B'}
CHANNEL_COLOR = {'luma': '#f2f2f2', 'r': '#e84438', 'g': '#3ec95a', 'b': '#3f8fe8'}

# ---------------- 剪映风深色配色 ----------------
BG = '#262626'          # 面板/页面底
CARD = '#333335'        # 下拉/数值框底
TRACK = '#3a3a3c'       # 普通滑块轨道
BORDER = '#3f3f42'
TEXT = '#e8e8ea'
TEXT_SUB = '#96969a'
TEXT_LABEL = '#9a9a9e'
ACCENT = '#1fc8c6'      # 勾选青
TRACK_HANDLE = '#ffffff'

# HSL 八色圆环固定色板(对齐剪映参考图)
HSL_SWATCH_COLORS = {
    'red': '#f04444', 'orange': '#e8963a', 'yellow': '#e8d42a',
    'green': '#3ec95a', 'cyan': '#3ec9c9', 'blue': '#3f8fe8',
    'purple': '#8a5ae0', 'magenta': '#d04aa0',
}

# 渐变轨道 stops: (位置 0~1, 颜色)
GRAD = {
    'temp': [(0.0, '#2b6cff'), (0.5, '#555558'), (1.0, '#ffd400')],
    'tint': [(0.0, '#22c04a'), (0.5, '#555558'), (1.0, '#b020c8')],
    'saturation': [(0.0, '#555558'), (1.0, '#ff2a2a')],
    'vibrance': [(0.0, '#555558'), (1.0, '#ff5a5a')],
    'hsl_hue': [(0.0, '#c026c8'), (0.5, '#e070a0'), (1.0, '#f0a040')],
    'hsl_sat': [(0.0, '#555558'), (1.0, '#ff2a2a')],
    'hsl_lum': [(0.0, '#5a0000'), (0.5, '#555558'), (1.0, '#ffffff')],
    'plain': [(0.0, TRACK), (1.0, TRACK)],
    'white': [(0.0, '#4a4a4c'), (1.0, '#ffffff')],
}



def _scale_ratio(bgr, ratio):
    """按宽高比例等比缩小预览帧; ratio>=1 时返回副本。仅用于界面预览, 不影响导出。"""
    if bgr is None:
        return None
    h, w = bgr.shape[:2]
    if ratio >= 1.0:
        return bgr.copy()
    nw, nh = max(1, int(round(w * ratio))), max(1, int(round(h * ratio)))
    return cv2.resize(bgr, (nw, nh), interpolation=cv2.INTER_AREA)


def _bgr_to_pixmap(bgr):
    if bgr is None:
        return QPixmap()
    rgb = np.ascontiguousarray(bgr[:, :, ::-1])
    h, w, _ = rgb.shape
    img = QImage(rgb.data, w, h, 3 * w, QImage.Format_RGB888).copy()
    return QPixmap.fromImage(img)


def _win_icon(kind, color):
    """自绘窗口控制按钮图标(最小化/最大化/还原/关闭), 避免字体缺字形。"""
    dpr = QApplication.instance().devicePixelRatio() if QApplication.instance() else 1.0
    s = 16
    phys = round(s * dpr)
    img = QImage(phys, phys, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.scale(dpr, dpr)
    p.setPen(QPen(QColor(color), 1.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    if kind == 'min':
        p.drawLine(4, 11, 12, 11)
    elif kind == 'max':
        p.drawRoundedRect(4, 4, 8, 8, 1.5, 1.5)
    elif kind == 'restore':
        p.drawRoundedRect(3.5, 3.5, 7, 7, 1.5, 1.5)
        p.drawRoundedRect(5.5, 5.5, 7, 7, 1.5, 1.5)
    elif kind == 'close':
        p.drawLine(4.5, 4.5, 11.5, 11.5)
        p.drawLine(11.5, 4.5, 4.5, 11.5)
    p.end()
    pm = QPixmap.fromImage(img)
    pm.setDevicePixelRatio(dpr)
    return QIcon(pm)


class ToggleCheckBox(QWidget):
    """勾选框: 未选深灰灰框, 选中青底白色对勾; 可选自带文字。"""

    toggled = Signal(bool)

    def __init__(self, text='', parent=None):
        super().__init__(parent)
        self._text = text
        self._checked = False
        self.setCursor(Qt.PointingHandCursor)

    def isChecked(self):
        return self._checked

    def setChecked(self, v):
        self._checked = bool(v)
        self.update()

    def sizeHint(self):
        fm = self.fontMetrics()
        if self._text:
            return QSize(16 + 8 + fm.horizontalAdvance(self._text),
                         max(22, fm.height()))
        return QSize(22, 22)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._checked = not self._checked
            self.update()
            self.toggled.emit(self._checked)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        h = self.height()
        box = 16
        bx, by = 0.0, (h - box) / 2.0
        if self._checked:
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(ACCENT)))
            p.drawRoundedRect(QRectF(bx, by, box, box), 4, 4)
            p.setPen(QPen(QColor('#ffffff'), 2.0))
            p.setBrush(Qt.NoBrush)
            tick = QPolygonF([
                QPointF(bx + 3.5, by + 8.5),
                QPointF(bx + 6.5, by + 11.5),
                QPointF(bx + 12.5, by + 4.5),
            ])
            p.drawPolyline(tick)
        else:
            p.setPen(QPen(QColor(BORDER), 1))
            p.setBrush(QBrush(QColor(CARD)))
            p.drawRoundedRect(QRectF(bx, by, box, box), 4, 4)
        if self._text:
            p.setPen(QColor(TEXT))
            tr = self.rect().adjusted(box + 8, 0, 0, 0)
            p.drawText(tr, Qt.AlignLeft | Qt.AlignVCenter, self._text)
        p.end()


class ResetButton(QPushButton):
    """环形回退箭头的组内重置按钮。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(28, 28)
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        c = QPointF(self.width() / 2, self.height() / 2)
        r = 8.5
        col = QColor(TEXT_SUB)
        p.setPen(QPen(col, 1.6))
        p.setBrush(Qt.NoBrush)
        rect = QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r)
        p.drawArc(rect, 50 * 16, 260 * 16)
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(col))
        tri = QPolygonF([
            QPointF(c.x() + r - 1, c.y() - r - 1),
            QPointF(c.x() + r + 3, c.y() - r + 3),
            QPointF(c.x() + r - 2, c.y() - r + 4),
        ])
        p.drawPolygon(tri)
        p.end()


class TriButton(QWidget):
    """折叠/展开小三角: 展开尖朝下, 折叠尖朝上。"""

    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(24, 24)
        self.setCursor(Qt.PointingHandCursor)
        self._expanded = True

    def set_expanded(self, expanded):
        self._expanded = expanded
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        cx, cy = w / 2.0, h / 2.0
        tw, th = 10.0, 7.0
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(QColor(TEXT)))
        if self._expanded:
            tri = QPolygonF([
                QPointF(cx - tw / 2, cy - th / 2),
                QPointF(cx + tw / 2, cy - th / 2),
                QPointF(cx, cy + th / 2),
            ])
        else:
            tri = QPolygonF([
                QPointF(cx - tw / 2, cy + th / 2),
                QPointF(cx + tw / 2, cy + th / 2),
                QPointF(cx, cy - th / 2),
            ])
        p.drawPolygon(tri)
        p.end()


class HslSwatch(QWidget):
    """HSL 八色正圆环:空心彩色细描边,选中时外圈白色高亮环。"""

    clicked = Signal(str)

    def __init__(self, key, color, parent=None):
        super().__init__(parent)
        self._key = key
        self._color = QColor(color)
        self._selected = False
        self.setFixedSize(30, 30)
        self.setCursor(Qt.PointingHandCursor)

    def set_selected(self, v):
        self._selected = v
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        c = QPointF(self.width() / 2, self.height() / 2)
        if self._selected:
            p.setPen(QPen(QColor('#ffffff'), 2))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(c, 13, 13)
        p.setPen(QPen(self._color, 2.5))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(c, 9.5, 9.5)
        p.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self._key)


class NumEdit(QLineEdit):
    """纯文本整数输入框(无上下按钮/无残留占位),对齐剪映数值框样式。"""

    valueChanged = Signal(int)

    def __init__(self, lo, hi, value, parent=None):
        super().__init__(parent)
        self._lo, self._hi = lo, hi
        self._v = int(value)
        self.setAlignment(Qt.AlignCenter)
        self.setFixedWidth(72)
        self.setFixedHeight(20)
        self.setValidator(QIntValidator(lo, hi, self))
        self.setText(str(self._v))
        self.editingFinished.connect(self._commit)

    def wheelEvent(self, event):
        # 禁用鼠标滚轮调值, 避免误触
        event.ignore()

    def value(self):
        return self._v

    def setValue(self, v):
        v = max(self._lo, min(self._hi, int(v)))
        if v != self._v:
            self._v = v
            self.setText(str(v))
            self.valueChanged.emit(v)
        else:
            self.setText(str(v))

    def _commit(self):
        txt = self.text().strip()
        try:
            v = int(txt)
        except ValueError:
            self.setText(str(self._v))
            return
        v = max(self._lo, min(self._hi, v))
        if v != self._v:
            self._v = v
            self.setText(str(v))
            self.valueChanged.emit(v)
        else:
            self.setText(str(v))


class _TitleLabel(QLabel):
    """可点击的分组标题, 点击触发折叠。"""

    clicked = Signal()

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.PointingHandCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class CollapsibleSection(QWidget):
    """可折叠分组: 勾选 + 标题/三角点击折叠 + 右侧重置按钮。"""

    resetRequested = Signal()

    def __init__(self, title, checked=True, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(2, 0, 6, 0)
        root.setSpacing(6)

        head = QHBoxLayout()
        head.setSpacing(6)
        self.check = ToggleCheckBox()
        self.check.setChecked(checked)
        head.addWidget(self.check)
        self.title_label = _TitleLabel(title)
        self.title_label.setStyleSheet(f'color: {TEXT}; font-size: 12px;')
        self.title_label.clicked.connect(self.toggle)
        head.addWidget(self.title_label)
        self.tri = TriButton()
        self.tri.clicked.connect(self.toggle)
        head.addWidget(self.tri)
        head.addStretch()
        self.reset_btn = ResetButton()
        self.reset_btn.clicked.connect(self.resetRequested.emit)
        head.addWidget(self.reset_btn)
        root.addLayout(head)

        self.body = QWidget()
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(20, 0, 0, 0)
        self.body_layout.setSpacing(5)
        root.addWidget(self.body)
        self._expanded = True
        # 垂直方向不被外部布局拉满, 高度只跟随内容(折叠后收缩到标题行)
        self.setSizePolicy(self.sizePolicy().horizontalPolicy(), QSizePolicy.Maximum)

    def toggle(self):
        self._expanded = not self._expanded
        lay = self.layout()
        if self._expanded:
            self.body.setVisible(True)
            lay.addWidget(self.body)  # 重新插回标题行之后
        else:
            self.body.setVisible(False)
            lay.removeWidget(self.body)  # 从布局移除, 避免隐藏内容残留占位
        lay.activate()
        self.updateGeometry()
        self.tri.set_expanded(self._expanded)


class ColorSlider(QSlider):
    """自绘渐变轨道 + 白色圆角竖条手柄的横向滑块。"""

    def __init__(self, lo, hi, gradient_key='plain', parent=None):
        super().__init__(Qt.Horizontal, parent)
        self._lo, self._hi = lo, hi
        self._stops = GRAD[gradient_key]
        self.setMinimumHeight(20)
        self.setRange(lo, hi)
        self.setStyleSheet(
            'QSlider::groove:horizontal { border: none; background: transparent; }'
            'QSlider::handle:horizontal { border: none; background: transparent; width: 4px; }'
        )

    def wheelEvent(self, event):
        # 禁用鼠标滚轮调值, 避免在参数区误触
        event.ignore()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        cy = h / 2.0
        grad = QLinearGradient(0, 0, w, 0)
        for pos, col in self._stops:
            grad.setColorAt(pos, QColor(col))
        p.setBrush(QBrush(grad))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(QRectF(0, cy - 1.5, w, 3), 1.5, 1.5)
        ratio = (self.value() - self._lo) / max(1, (self._hi - self._lo))
        hx = ratio * w
        p.setBrush(QBrush(QColor(TRACK_HANDLE)))
        p.drawRoundedRect(QRectF(hx - 2, cy - 7, 4, 14), 2, 2)
        p.end()


class CurveCanvas(QWidget):
    """四通道曲线画布: 单击空白加点并拖拽, 拖动已有控制点, 右键删点。"""

    changed = Signal()

    HIT_RADIUS = 15

    def __init__(self, curves, channel='luma', parent=None):
        super().__init__(parent)
        self._curves = curves
        self.channel = channel
        self._drag_idx = -1
        self.setFixedHeight(290)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.setMouseTracking(True)

    def set_channel(self, ch):
        self.channel = ch
        self._drag_idx = -1
        self.update()

    def _pts(self):
        return coloring._sanitize_points(self._curves[self.channel])

    def _to_canvas(self, x, y):
        w, h = self.width(), self.height()
        return x / 255.0 * w, (1 - y / 255.0) * h

    def _to_value(self, cx, cy):
        w, h = self.width(), self.height()
        x = cx / max(1, w) * 255.0
        y = (1 - cy / max(1, h)) * 255.0
        return float(max(0, min(255, x))), float(max(0, min(255, y)))

    def _channel_color(self):
        return QColor(CHANNEL_COLOR.get(self.channel, '#ffffff'))

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor('#59595b'))
        p.setPen(QPen(QColor('#6e6e70'), 1))
        for v in (64, 128, 192):
            gx, _ = self._to_canvas(v, 0)
            p.drawLine(int(gx), 0, int(gx), h)
            _, gy = self._to_canvas(0, v)
            p.drawLine(0, int(gy), w, int(gy))
        pts = self._pts()
        ch_col = self._channel_color()
        # 与调色管线一致的 Catmull-Rom 平滑样条: 按 256 级 LUT 采样成曲线, 不再画控制点折线
        lut = coloring._curve_lut(pts)
        poly = QPolygonF()
        for x in range(256):
            cx, cy = self._to_canvas(float(x), float(lut[x]))
            poly.append(QPointF(cx, cy))
        p.setPen(QPen(ch_col, 1.5))
        p.setBrush(Qt.NoBrush)
        p.drawPolyline(poly)
        for i, (x, y) in enumerate(pts):
            cx, cy = self._to_canvas(x, y)
            active = i == self._drag_idx
            p.setBrush(QBrush(QColor('#ffffff')))
            p.setPen(QPen(ch_col if not active else QColor('#ffffff'), 1.5))
            p.drawRect(QRectF(cx - 3, cy - 3, 6, 6))
        p.end()

    def _hit(self, cx, cy):
        pts = self._pts()
        for i, (x, y) in enumerate(pts):
            px, py = self._to_canvas(x, y)
            if (px - cx) ** 2 + (py - cy) ** 2 <= self.HIT_RADIUS ** 2:
                return i
        return -1

    def _commit(self, pts):
        self._curves[self.channel] = coloring._sanitize_points(pts)
        self.changed.emit()
        self.update()

    def mousePressEvent(self, event):
        cx, cy = event.position().x(), event.position().y()
        idx = self._hit(cx, cy)
        if event.button() == Qt.RightButton:
            pts = self._pts()
            if 0 < idx < len(pts) - 1:
                pts.pop(idx)
                self._commit(pts)
            return
        if idx < 0:
            # 单击空白: 在点击位置新增控制点并直接进入拖拽
            x, y = self._to_value(cx, cy)
            pts = self._pts()
            pts.append([x, y])
            pts = coloring._sanitize_points(pts)
            self._curves[self.channel] = pts
            # 定位新点索引(坐标最接近)
            self._drag_idx = min(range(len(pts)),
                                 key=lambda k: abs(pts[k][0] - x) + abs(pts[k][1] - y))
            self.changed.emit()
            self.update()
        else:
            self._drag_idx = idx

    def mouseMoveEvent(self, event):
        cx, cy = event.position().x(), event.position().y()
        if self._drag_idx < 0:
            # 悬停手势: 移到控制点上显示拖动光标
            self.setCursor(Qt.PointingHandCursor if self._hit(cx, cy) >= 0 else Qt.ArrowCursor)
            return
        x, y = self._to_value(cx, cy)
        pts = self._pts()
        pts[self._drag_idx] = [x, y]
        self._commit(pts)

    def mouseReleaseEvent(self, event):
        self._drag_idx = -1

    def mouseDoubleClickEvent(self, event):
        cx, cy = event.position().x(), event.position().y()
        if self._hit(cx, cy) >= 0:
            return
        x, y = self._to_value(cx, cy)
        pts = self._pts()
        pts.append([x, y])
        self._commit(pts)


class ColorDialog(QDialog):
    """调色二级页。parent 为主窗口, original_bgr 为当前帧 BGR。"""

    def __init__(self, original_bgr, params, parent=None):
        super().__init__(parent)
        self._original = original_bgr
        self._preview_half = _scale_ratio(original_bgr, 0.5) if original_bgr is not None else None
        self._preview_quarter = _scale_ratio(original_bgr, 0.25) if original_bgr is not None else None
        self.params = coloring.normalize_params(params)
        self._settings = QSettings('WorkBuddy', 'DJI MOV-TO-PIC EXPORT')
        # 三档预览: original 原片三线性 / clear 宽高减半三线性 / smooth 宽高1/4最近邻
        self._quality = self._settings.value('color_preview_quality', 'original')
        if self._quality not in ('original', 'clear', 'smooth'):
            # 兼容旧版存储值 hd/smooth
            self._quality = 'smooth' if self._quality == 'smooth' else 'original'
        self._lut_cache = {}
        self._lut_library = self._load_lut_library()
        self._prefetch_luts()
        self._preview_lut_path = self.params['lut_path']
        self._preview_pm = None
        self._sliders = {}
        self._hsl_sliders = {}
        self._hsl_color = HSL_COLOR_KEYS[0]

        self._preview_timer = QTimer(self)
        self._preview_timer.setSingleShot(True)
        self._preview_timer.setInterval(70)
        self._preview_timer.timeout.connect(self._refresh_preview)
        self._curve_canvas = None

        self.setWindowTitle(T('color_title'))
        self.resize(1280, 760)
        # 无边框 + 自绘标题栏: 顶栏与面板同底色, 无系统标题栏分隔线
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self._drag_pos = None
        self.setWindowModality(Qt.ApplicationModal)
        self._build_ui()
        self._refresh_preview()
        # 默认最大化铺满当前显示器工作区, 自适应 1080/2K/4K, 保留标题栏与任务栏可还原
        self.showMaximized()

    # ---------- 构建 ----------
    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(12)

        # 左预览
        preview_box = QFrame()
        pv = QVBoxLayout(preview_box)
        pv.setContentsMargins(0, 0, 0, 0)
        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignCenter)
        self.preview_label.setMinimumSize(320, 300)
        self.preview_label.setStyleSheet('background:transparent; border-radius:8px;')
        self.preview_label.installEventFilter(self)
        pv.addWidget(self.preview_label, 1)
        self._build_quality_popup(preview_box)

        # 右侧页签
        right_wrap = QWidget()
        right = QVBoxLayout(right_wrap)
        right.setSpacing(8)
        self.tabs = QTabWidget()
        tabs = self.tabs
        tabs.setDocumentMode(True)
        tabs.setElideMode(Qt.ElideNone)
        tabs.addTab(self._build_basic_page(), T('tab_basic'))
        tabs.addTab(self._build_hsl_page(), T('tab_hsl'))
        tabs.addTab(self._build_curve_page(), T('tab_curve'))
        right.addWidget(tabs, 1)
        right.addLayout(self._build_bottom_bar())

        # 左右可拖拽分隔条, 自由分配预览区/调色面板宽度
        self._splitter = QSplitter(Qt.Horizontal)
        self._splitter.setHandleWidth(8)
        self._splitter.setChildrenCollapsible(False)
        preview_box.setMinimumWidth(320)
        right_wrap.setMinimumWidth(300)
        self._splitter.addWidget(preview_box)
        self._splitter.addWidget(right_wrap)
        self._splitter.setStretchFactor(0, 3)
        self._splitter.setStretchFactor(1, 2)
        saved = self._settings.value('color_splitter_sizes', None)
        if saved:
            try:
                self._splitter.setSizes([int(x) for x in saved])
            except (TypeError, ValueError):
                pass
        self._splitter.splitterMoved.connect(self._save_splitter_sizes)

        # 自绘标题栏: 与面板同底色、无分隔线, 标题 + 窗口控制按钮
        title_bar = QWidget()
        title_bar.setObjectName('titleBar')
        self._title_bar = title_bar
        tb = QHBoxLayout(title_bar)
        tb.setContentsMargins(4, 2, 4, 2)
        tb.setSpacing(10)
        title_lbl = QLabel(T('color_title'))
        title_lbl.setStyleSheet(f'font-size:13px; font-weight:600; color:{TEXT};')
        tb.addWidget(title_lbl)
        tb.addStretch()
        self._win_min = QToolButton()
        self._win_min.setProperty('winbtn', True)
        self._win_min.setIconSize(QSize(16, 16))
        self._win_min.clicked.connect(self.showMinimized)
        self._win_max = QToolButton()
        self._win_max.setProperty('winbtn', True)
        self._win_max.setIconSize(QSize(16, 16))
        self._win_max.clicked.connect(self._toggle_maximize)
        self._win_close = QToolButton()
        self._win_close.setProperty('winbtn', 'close')
        self._win_close.setIconSize(QSize(16, 16))
        self._win_close.clicked.connect(self.reject)
        self._refresh_win_icons()
        tb.addWidget(self._win_min)
        tb.addWidget(self._win_max)
        tb.addWidget(self._win_close)
        root.addWidget(title_bar)

        root.addWidget(self._splitter, 1)
        self.setStyleSheet(self._dark_qss())

    def _save_splitter_sizes(self, *_):
        self._settings.setValue('color_splitter_sizes', self._splitter.sizes())

    def _refresh_win_icons(self):
        if not hasattr(self, '_win_min'):
            return
        self._win_min.setIcon(_win_icon('min', TEXT))
        self._win_max.setIcon(_win_icon('restore' if self.isMaximized() else 'max', TEXT))
        self._win_close.setIcon(_win_icon('close', TEXT))

    def _toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def _in_title_bar(self, pos):
        return self._title_bar.rect().contains(self._title_bar.mapFrom(self, pos))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self._in_title_bar(event.pos()):
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        super().mouseReleaseEvent(event)

    def changeEvent(self, event):
        if event.type() == QEvent.WindowStateChange:
            self._refresh_win_icons()
        super().changeEvent(event)

    # ---------- 预览画质三档角标 ----------
    def _build_quality_popup(self, host):
        # 右上角半透明角标按钮
        self.q_fab = QPushButton(host)
        self.q_fab.setObjectName('qFab')
        self.q_fab.setCursor(Qt.PointingHandCursor)
        self.q_fab.clicked.connect(self._toggle_q_menu)

        # 半透明弹出菜单(作为预览容器子控件叠加置顶, 避免顶层窗口背景透明)
        self.q_menu = QFrame(host)
        self.q_menu.setObjectName('qMenu')
        self.q_menu.setVisible(False)
        self.q_menu.setStyleSheet(f"""
            QFrame#qMenu {{ background: rgba(31,31,32,.95); border: 1px solid rgba(63,63,66,.8); border-radius: 8px; }}
            QFrame#qItem {{ background: transparent; border-radius: 8px; }}
            QFrame#qItem:hover {{ background: #646464; }}
            QLabel#qTitle {{ color: {TEXT}; font-size: 12.5px; }}
            QLabel#qSub {{ color: {TEXT_SUB}; font-size: 11px; }}
        """)
        self.q_menu.setFixedWidth(264)
        menu_lay = QVBoxLayout(self.q_menu)
        menu_lay.setContentsMargins(5, 5, 5, 5)
        menu_lay.setSpacing(2)

        self._q_items = []
        for key, t_key, s_key in [
            ('original', 'color_q_original', 'color_q_original_sub'),
            ('clear', 'color_q_clear', 'color_q_clear_sub'),
            ('smooth', 'color_q_smooth', 'color_q_smooth_sub'),
        ]:
            item = QFrame()
            item.setObjectName('qItem')
            item.setCursor(Qt.PointingHandCursor)
            item.setAttribute(Qt.WA_Hover)
            item.setMinimumHeight(44)
            item.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            body = QVBoxLayout(item)
            body.setContentsMargins(10, 9, 10, 9)
            body.setSpacing(5)
            title = QLabel(T(t_key)); title.setObjectName('qTitle'); title.setWordWrap(False)
            sub = QLabel(T(s_key)); sub.setObjectName('qSub'); sub.setWordWrap(False)
            for lbl in (title, sub):
                lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            body.addWidget(title); body.addWidget(sub)
            item._q_key = key
            item.installEventFilter(self)
            menu_lay.addWidget(item)
            self._q_items.append((key, item))

        host.installEventFilter(self)
        self.q_menu.installEventFilter(self)
        self.q_fab.installEventFilter(self)
        self.installEventFilter(self)

        self._refresh_q_fab_text()

    def _refresh_q_fab_text(self):
        key = {'original': 'color_q_original', 'clear': 'color_q_clear',
               'smooth': 'color_q_smooth'}[self._quality]
        self.q_fab.setText(T(key) + '  ▾')

    def _layout_q_fab(self):
        if not hasattr(self, 'q_fab'):
            return
        self.q_fab.adjustSize()
        self.q_fab.move(self.preview_label.width() - self.q_fab.width() - 10, 10)

    def _toggle_q_menu(self):
        if self.q_menu.isVisible():
            self.q_menu.hide()
            return
        self.q_menu.adjustSize()
        ph = self.q_fab.parentWidget()
        fab_pos = self.q_fab.mapTo(ph, QPoint(0, 0))
        x = fab_pos.x() + self.q_fab.width() - self.q_menu.width()
        y = fab_pos.y() + self.q_fab.height() + 6
        self.q_menu.move(max(x, 10), y)
        self.q_menu.raise_()
        self.q_menu.show()

    def _on_quality_picked(self, key):
        self._quality = key
        self._settings.setValue('color_preview_quality', key)
        self.q_menu.hide()
        self._refresh_q_fab_text()
        self._refresh_preview()

    def _dark_qss(self):
        return f"""
        QDialog {{ background: {BG}; color: {TEXT}; }}
        QWidget {{ color: {TEXT}; font-size: 12px; }}
        QWidget#titleBar {{ background: {BG}; }}
        QToolButton[winbtn="true"] {{ background: transparent; border: none; border-radius: 8px; min-width: 38px; min-height: 32px; color: {TEXT}; }}
        QToolButton[winbtn="true"]:hover {{ background: #3a3a3d; }}
        QToolButton[winbtn="close"]:hover {{ background: #E07A76; color: #FFFFFF; }}
        QLabel {{ color: {TEXT}; }}
        QLabel#subtitle {{ color: {TEXT_SUB}; font-size: 12px; }}
        QLabel#label {{ color: {TEXT_LABEL}; font-size: 11.5px; }}
        QLabel#sect {{ color: {TEXT}; font-size: 12px; font-weight: 600; }}
        QTabWidget {{ background: {BG}; }}
        QTabBar {{ background: {BG}; }}
        QTabWidget::pane {{ border: none; background: {BG}; }}
        QTabBar::tab {{ background: transparent; color: {TEXT_SUB}; padding: 7px 16px; font-size: 12px; border: 1px solid transparent; border-radius: 999px; margin: 4px 2px; }}
        QTabBar::tab:selected {{ background: #2e2e30; color: {ACCENT}; border-bottom: 2px solid {ACCENT}; }}
        QTabBar::tab:hover:!selected {{ color: {TEXT}; }}
        QComboBox {{ background: {CARD}; color: {TEXT}; border: 1px solid {BORDER}; border-radius: 8px; padding: 6px 10px; min-height: 18px; }}
        QComboBox::drop-down {{ border: none; width: 20px; }}
        QComboBox QAbstractItemView {{
            background: #303030; color: {TEXT}; border: 1px solid {BORDER}; outline: none;
            selection-background-color: #454545; selection-color: {TEXT};
        }}
        QComboBox QAbstractItemView::item {{ padding: 3px 10px; min-height: 15px; font-size: 11.5px; border-radius: 8px; margin: 1px 5px; }}
        QComboBox QAbstractItemView::item:hover {{ background: #646464; color: #ffffff; }}
        QComboBox QAbstractItemView::item:selected {{ background: #454545; color: #ffffff; }}
        QPushButton {{ background: {CARD}; color: {TEXT}; border: 1px solid {BORDER}; border-radius: 8px; padding: 6px 12px; font-size: 12px; }}
        QPushButton:hover {{ background: #3a3a3d; }}
        QPushButton#ghost {{ background: transparent; }}
        QPushButton#primary {{ background: {ACCENT}; color: #fff; border: none; font-weight: 600; }}
        QPushButton#chbtn {{ border: none; border-radius: 6px; color: #fff; font-weight: 600; font-size: 11px; min-width: 28px; min-height: 28px; padding: 0; }}
        QPushButton#chbtn:checked {{ border: 2px solid #ffffff; }}
        QLineEdit {{ background: {CARD}; color: {TEXT}; border: 1px solid {BORDER}; border-radius: 8px; padding: 3px 8px; }}
        QLineEdit:focus {{ border: 1px solid {ACCENT}; }}
        QScrollArea {{ border: none; background: {BG}; }}
        QWidget#colorPage {{ background: {BG}; }}
        QScrollBar:vertical {{ background: transparent; width: 8px; }}
        QScrollBar::handle:vertical {{ background: #4a4a4d; border-radius: 4px; }}
        QSplitter::handle {{ background: {BORDER}; border-radius: 2px; }}
        QSplitter::handle:hover {{ background: {ACCENT}; }}
        QPushButton#qFab {{
            background: rgba(31,31,32,.72); border: 1px solid rgba(63,63,66,.8); border-radius: 8px;
            color: {TEXT}; padding: 4px 10px; font-size: 12px;
        }}
        QPushButton#qFab:hover {{ background: rgba(58,58,61,.85); }}
        """

    # ---------- 底部操作栏 ----------
    def _build_bottom_bar(self):
        bar = QHBoxLayout()
        bar.addStretch()
        btn_cancel = QPushButton(T('btn_cancel'))
        btn_cancel.setObjectName('ghost')
        btn_cancel.clicked.connect(self.reject)
        bar.addWidget(btn_cancel)
        btn_apply = QPushButton(T('color_apply'))
        btn_apply.setObjectName('primary')
        btn_apply.clicked.connect(self.accept)
        bar.addWidget(btn_apply)
        return bar

    # ---------- 滑块行 ----------
    def _spinbox(self, lo, hi, value):
        return NumEdit(lo, hi, int(value))

    def _slider_row(self, key, lo, hi, grad_key):
        row = QHBoxLayout()
        row.setSpacing(8)
        name = QLabel(T(KEY2I18N[key]))
        name.setMinimumWidth(72)
        name.setObjectName('label')
        row.addWidget(name)
        slider = ColorSlider(lo, hi, grad_key)
        slider.setValue(int(self.params[key]))
        slider.valueChanged.connect(lambda v, k=key: self._on_slider(k, v))
        row.addWidget(slider, 1)
        sp = self._spinbox(lo, hi, self.params[key])
        sp.valueChanged.connect(lambda v, k=key: self._on_slider_spin(k, v))
        self._sliders[key] = (slider, sp)
        row.addWidget(sp)
        return row

    def _section_title(self, text):
        lbl = QLabel(text)
        lbl.setObjectName('sect')
        return lbl

    # ---- 基础页 ----
    def _build_basic_page(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        panel = QWidget()
        panel.setObjectName('colorPage')
        pl = QVBoxLayout(panel)
        pl.setSpacing(10)
        pl.setContentsMargins(4, 4, 12, 4)

        # LUT 组
        lut_sec = CollapsibleSection(T('color_lut'), self.params.get('lut_enabled', True))
        lut_sec.check.toggled.connect(self._on_lut_toggled)
        lut_sec.resetRequested.connect(self._on_reset_lut)
        pl.addWidget(lut_sec)
        name_row = QHBoxLayout()
        name_row.setSpacing(8)
        name_lbl = QLabel(T('color_lut_name'))
        name_lbl.setMinimumWidth(72)
        name_lbl.setObjectName('label')
        name_row.addWidget(name_lbl)
        self.lut_combo = QComboBox()
        self.lut_combo.setMaxVisibleItems(8)
        self._reload_lut_combo()
        self.lut_combo.highlighted.connect(self._on_lut_hover)
        self.lut_combo.activated.connect(self._on_lut_activated)
        self.lut_combo.view().installEventFilter(self)
        self.lut_combo.view().viewport().installEventFilter(self)
        # 下拉视图深色调色板兜底, 避免白底白字
        _vp = self.lut_combo.view()
        _vp.setMouseTracking(True)
        _vp_pal = _vp.palette()
        _vp_pal.setColor(QPalette.Window, QColor(CARD))
        _vp_pal.setColor(QPalette.Base, QColor(CARD))
        _vp_pal.setColor(QPalette.Text, QColor(TEXT))
        _vp_pal.setColor(QPalette.Highlight, QColor('#3d3d40'))
        _vp_pal.setColor(QPalette.HighlightedText, QColor(TEXT))
        _vp.setPalette(_vp_pal)
        name_row.addWidget(self.lut_combo, 1)
        lut_sec.body_layout.addLayout(name_row)
        lut_sec.body_layout.addLayout(self._lut_slider_row('lut_strength', 0, 100, 'white'))

        # 调整组
        adj_sec = CollapsibleSection(T('color_group_adjust'), self.params['enabled'])
        adj_sec.check.toggled.connect(self._on_enable_toggled)
        adj_sec.resetRequested.connect(self._on_reset_adjust)
        pl.addWidget(adj_sec)

        adj_sec.body_layout.addWidget(self._section_title(T('color_group_color')))
        for key, _label, lo, hi, _d in coloring.SLIDER_SPECS['color']:
            adj_sec.body_layout.addLayout(self._slider_row(key, lo, hi, self._grad_for(key)))

        adj_sec.body_layout.addWidget(self._section_title(T('color_group_light')))
        for key, _label, lo, hi, _d in coloring.SLIDER_SPECS['light']:
            adj_sec.body_layout.addLayout(self._slider_row(key, lo, hi, 'plain'))

        adj_sec.body_layout.addWidget(self._section_title(T('color_group_effect')))
        for key, _label, lo, hi, _d in coloring.SLIDER_SPECS['effect']:
            adj_sec.body_layout.addLayout(self._slider_row(key, lo, hi, 'plain'))
        pl.addStretch()
        scroll.setWidget(panel)
        return scroll

    def _grad_for(self, key):
        return {'temp': 'temp', 'tint': 'tint', 'saturation': 'saturation',
                'vibrance': 'vibrance'}.get(key, 'plain')

    def _lut_slider_row(self, key, lo, hi, grad_key):
        row = QHBoxLayout()
        row.setSpacing(8)
        label = T('color_lut_strength')
        name = QLabel(label)
        name.setMinimumWidth(72)
        name.setObjectName('label')
        row.addWidget(name)
        slider = ColorSlider(lo, hi, grad_key)
        slider.setValue(int(self.params[key]))
        slider.valueChanged.connect(lambda v, k=key: self._on_lut_slider(k, v))
        row.addWidget(slider, 1)
        sp = self._spinbox(lo, hi, self.params[key])
        sp.valueChanged.connect(lambda v, k=key: self._on_lut_spin(k, v))
        self._sliders[key] = (slider, sp)
        row.addWidget(sp)
        return row

    # ---- HSL 页 ----
    def _build_hsl_page(self):
        panel = QWidget()
        panel.setObjectName('colorPage')
        pl = QVBoxLayout(panel)
        pl.setSpacing(10)
        pl.setContentsMargins(4, 4, 12, 4)

        hsl_sec = CollapsibleSection(T('hsl_base'), True)
        hsl_sec.resetRequested.connect(self._on_reset_hsl)
        pl.addWidget(hsl_sec)

        # 八色圆环
        swatch_row = QHBoxLayout()
        swatch_row.setSpacing(8)
        self._hsl_buttons = {}
        for key in HSL_COLOR_KEYS:
            sw = HslSwatch(key, HSL_SWATCH_COLORS[key])
            sw.setToolTip(T(HSL_NAME_I18N[key]))
            sw.clicked.connect(self._select_hsl)
            self._hsl_buttons[key] = sw
            swatch_row.addWidget(sw)
        swatch_row.addStretch()
        hsl_sec.body_layout.addLayout(swatch_row)

        for dim in ('h', 's', 'l'):
            hsl_sec.body_layout.addLayout(self._hsl_slider_row(dim))
        pl.addStretch()
        self._select_hsl(self._hsl_color)
        return panel

    def _hsl_slider_row(self, dim):
        row = QHBoxLayout()
        row.setSpacing(8)
        name = QLabel(T(HSL_KEY2I18N[dim]))
        name.setMinimumWidth(72)
        name.setObjectName('label')
        row.addWidget(name)
        grad = {'h': 'hsl_hue', 's': 'hsl_sat', 'l': 'hsl_lum'}[dim]
        slider = ColorSlider(-100, 100, grad)
        slider.valueChanged.connect(lambda v, d=dim: self._on_hsl_slider(d, v))
        row.addWidget(slider, 1)
        sp = self._spinbox(-100, 100, 0)
        sp.valueChanged.connect(lambda v, d=dim: self._on_hsl_spin(d, v))
        self._hsl_sliders[dim] = (slider, sp)
        row.addWidget(sp)
        return row

    def _select_hsl(self, key):
        self._hsl_color = key
        for k, b in self._hsl_buttons.items():
            b.set_selected(k == key)
        cfg = self.params['hsl'][key]
        for dim, (slider, sp) in self._hsl_sliders.items():
            slider.blockSignals(True)
            sp.blockSignals(True)
            slider.setValue(cfg[dim])
            sp.setValue(cfg[dim])
            slider.blockSignals(False)
            sp.blockSignals(False)

    def _on_hsl_slider(self, dim, value):
        self.params['hsl'][self._hsl_color][dim] = int(value)
        self._hsl_sliders[dim][1].blockSignals(True)
        self._hsl_sliders[dim][1].setValue(int(value))
        self._hsl_sliders[dim][1].blockSignals(False)
        self._schedule_refresh()

    def _on_hsl_spin(self, dim, value):
        self.params['hsl'][self._hsl_color][dim] = int(value)
        self._hsl_sliders[dim][0].blockSignals(True)
        self._hsl_sliders[dim][0].setValue(int(value))
        self._hsl_sliders[dim][0].blockSignals(False)
        self._schedule_refresh()

    # ---- 曲线页 ----
    def _build_curve_page(self):
        panel = QWidget()
        panel.setObjectName('colorPage')
        pl = QVBoxLayout(panel)
        pl.setSpacing(10)
        pl.setContentsMargins(4, 4, 12, 4)

        curve_sec = CollapsibleSection(T('curve_rgb'), True)
        curve_sec.resetRequested.connect(self._on_reset_channel)
        pl.addWidget(curve_sec)

        ch_row = QHBoxLayout()
        self._channel_group = QButtonGroup(self)
        self._channel_group.setExclusive(True)
        for ch in coloring.CURVE_CHANNELS:
            b = QPushButton(CHANNEL_LABEL[ch])
            b.setObjectName('chbtn')
            b.setCheckable(True)
            b.setStyleSheet(f'QPushButton#chbtn{{ background: {CHANNEL_COLOR[ch]}; color: {"#111" if ch == "luma" else "#fff"}; }}')
            if ch == 'luma':
                b.setChecked(True)
            b.clicked.connect(lambda _=False, c=ch: self._on_channel(c))
            self._channel_group.addButton(b)
            ch_row.addWidget(b)
        ch_row.addStretch()
        curve_sec.body_layout.addLayout(ch_row)

        self._curve_canvas = CurveCanvas(self.params['curves'], 'luma')
        self._curve_canvas.changed.connect(self._schedule_refresh)
        curve_sec.body_layout.addWidget(self._curve_canvas)
        pl.addStretch()
        return panel

    # ---------- 事件 ----------
    def _schedule_refresh(self):
        self._preview_timer.start()

    def _on_enable_toggled(self, checked):
        self.params['enabled'] = bool(checked)
        self._schedule_refresh()

    def _on_lut_toggled(self, checked):
        self.params['lut_enabled'] = bool(checked)
        self._schedule_refresh()

    def _on_slider(self, key, value):
        self.params[key] = int(value)
        sp = self._sliders[key][1]
        sp.blockSignals(True)
        sp.setValue(int(value))
        sp.blockSignals(False)
        self._schedule_refresh()

    def _on_slider_spin(self, key, value):
        self.params[key] = int(value)
        slider = self._sliders[key][0]
        slider.blockSignals(True)
        slider.setValue(int(value))
        slider.blockSignals(False)
        self._schedule_refresh()

    def _on_lut_slider(self, key, value):
        self.params[key] = int(value)
        sp = self._sliders[key][1]
        sp.blockSignals(True)
        sp.setValue(int(value))
        sp.blockSignals(False)
        self._schedule_refresh()

    def _on_lut_spin(self, key, value):
        self.params[key] = int(value)
        slider = self._sliders[key][0]
        slider.blockSignals(True)
        slider.setValue(int(value))
        slider.blockSignals(False)
        self._schedule_refresh()

    def _on_channel(self, ch):
        self._curve_canvas.set_channel(ch)

    def _on_reset_channel(self):
        for ch in coloring.CURVE_CHANNELS:
            self.params['curves'][ch] = [[0, 0], [255, 255]]
        self._curve_canvas.update()
        self._schedule_refresh()

    def _sync_slider(self, key, value):
        slider, sp = self._sliders[key]
        slider.blockSignals(True)
        sp.blockSignals(True)
        slider.setValue(int(value))
        sp.setValue(int(value))
        slider.blockSignals(False)
        sp.blockSignals(False)

    def _on_reset_lut(self):
        self.params['lut_path'] = ''
        self.params['lut_strength'] = 100
        self._preview_lut_path = ''
        self._reload_lut_combo()
        self._sync_slider('lut_strength', 100)
        self._schedule_refresh()

    def _on_reset_adjust(self):
        for grp in ('color', 'light', 'effect'):
            for key, _label, lo, hi, dflt in coloring.SLIDER_SPECS[grp]:
                self.params[key] = dflt
                self._sync_slider(key, dflt)
        self._schedule_refresh()

    def _on_reset_hsl(self):
        for c in HSL_COLOR_KEYS:
            self.params['hsl'][c] = {'h': 0, 's': 0, 'l': 0}
        self._select_hsl(self._hsl_color)
        self._schedule_refresh()

    # ---------- LUT 库 ----------
    def _load_lut_library(self):
        raw = QSettings('WorkBuddy', 'DJI MOV-TO-PIC EXPORT').value('color_lut_library', '')
        if not raw:
            return []
        try:
            data = json.loads(raw)
            return [p for p in data if isinstance(p, str)] if isinstance(data, list) else []
        except (ValueError, TypeError):
            return []

    def _prefetch_luts(self):
        """后台线程预解析 LUT 库入缓存, 悬停命中即取, 避免首划过解析卡顿。"""
        def worker():
            for path in self._lut_library:
                if not path or path in self._lut_cache:
                    continue
                try:
                    self._lut_cache[path] = coloring.load_cube_lut(path)
                except Exception:
                    self._lut_cache[path] = None
        threading.Thread(target=worker, daemon=True).start()

    def _save_lut_library(self):
        QSettings('WorkBuddy', 'DJI MOV-TO-PIC EXPORT').setValue(
            'color_lut_library', json.dumps(self._lut_library, ensure_ascii=False))

    def _reload_lut_combo(self):
        self.lut_combo.blockSignals(True)
        self.lut_combo.clear()
        self.lut_combo.addItem(T('color_lut_import'), '__import__')
        self.lut_combo.addItem(T('color_lut_none'), '')
        for path in self._lut_library:
            self.lut_combo.addItem(os.path.basename(path), path)
        cur = self.params['lut_path']
        idx = 1
        for i in range(self.lut_combo.count()):
            if self.lut_combo.itemData(i) == cur:
                idx = i
                break
        self.lut_combo.setCurrentIndex(idx)
        self.lut_combo.blockSignals(False)

    def _on_lut_hover(self, index):
        data = self.lut_combo.itemData(index)
        if data == '__import__':
            return
        # 悬停临时套用该 LUT 预览, 不改动当前选中
        self._preview_lut_path = data or ''
        self._schedule_refresh()

    def _on_lut_activated(self, index):
        data = self.lut_combo.itemData(index)
        if data == '__import__':
            self._on_import_lut()
            return
        self.params['lut_path'] = data or ''
        self._preview_lut_path = self.params['lut_path']
        self._schedule_refresh()

    def _on_import_lut(self):
        path, _ = QFileDialog.getOpenFileName(
            self, T('color_lut_import'), '', 'Cube LUT (*.cube)')
        if not path:
            return
        lut = coloring.load_cube_lut(path)
        if lut is None:
            QMessageBox.warning(self, T('color_title'), T('color_lut_bad'))
            return
        self._lut_cache[path] = lut
        if path not in self._lut_library:
            self._lut_library.append(path)
            self._save_lut_library()
        self.params['lut_path'] = path
        self._preview_lut_path = path
        self._reload_lut_combo()
        self._schedule_refresh()

    def eventFilter(self, obj, event):
        # 画质菜单条目点击
        for k, it in getattr(self, '_q_items', []):
            if obj is it and event.type() == QEvent.MouseButtonPress:
                self._on_quality_picked(k)
                return True
        # 点击菜单/角标以外区域时收起画质菜单
        if getattr(self, 'q_menu', None) and self.q_menu.isVisible() and event.type() == QEvent.MouseButtonPress:
            g = event.globalPosition().toPoint()
            if not self.q_menu.rect().contains(self.q_menu.mapFromGlobal(g)) \
                    and not self.q_fab.rect().contains(self.q_fab.mapFromGlobal(g)):
                self.q_menu.hide()
        if obj is getattr(self, 'preview_label', None) and event.type() == QEvent.Resize:
            self._fit_preview()
            self._layout_q_fab()
            return super().eventFilter(obj, event)
        if not hasattr(self, 'lut_combo'):
            return super().eventFilter(obj, event)
        view = self.lut_combo.view()
        if obj in (view, view.viewport()):
            if event.type() == QEvent.MouseMove:
                idx = view.indexAt(event.pos())
                if idx.isValid():
                    self._on_lut_hover(idx.row())
            elif event.type() == QEvent.Hide:
                # 下拉弹窗关闭且未点击确认时, 预览回到当前已选 LUT
                self._preview_lut_path = self.params['lut_path']
                self._schedule_refresh()
        return super().eventFilter(obj, event)

    def _refresh_preview(self):
        if self._quality == 'original':
            src, nearest = self._original, False
        elif self._quality == 'clear':
            src, nearest = self._preview_half, False
        else:
            src, nearest = self._preview_quarter, True
        if src is None:
            return
        p = dict(self.params)
        p['lut_path'] = self._preview_lut_path
        graded = coloring.apply_color(src, p, self._lut_cache, lut_nearest=nearest)
        self._preview_pm = _bgr_to_pixmap(graded)
        self._fit_preview()

    def _fit_preview(self):
        """等比完整适配预览框: 横屏贴左右、上下留边; 竖屏贴上下、左右留边, 窗口缩放跟随。"""
        if self._preview_pm is None or self._preview_pm.isNull():
            return
        pm = self._preview_pm.scaled(self.preview_label.size(),
                                     Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.preview_label.setPixmap(pm)

    def showEvent(self, event):
        super().showEvent(event)
        # 首次显示布局完成后再按最终尺寸等比适配, 避免打开时画面偏小、四周大黑边
        self._fit_preview()

    def get_params(self):
        return self.params
