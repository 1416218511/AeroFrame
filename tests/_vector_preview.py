# -*- coding: utf-8 -*-
"""临时: 方案B QPainter 矢量复刻三角叠层占位图标, 离屏渲染候选图。"""
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QImage, QPainter, QColor, QBrush, QPainterPath, QPen

TEAL = '#14E6D6'   # 顶部亮青绿
MID  = '#3FA6AC'   # 中部青蓝
SIDE = '#2FC2B5'   # 右竖青绿
DEEP = '#13688A'   # 左下深青
NAVY = '#0E4E66'
WHITE = '#FFFFFF'

def paint(scale, size=256):
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.scale(scale, scale)
    S = 64.0

    # 外三角圆角轮廓(裁剪遮罩)
    mask = QPainterPath()
    mask.moveTo(21, 10)
    mask.quadTo(13, 11, 13, 19)          # 左上圆角
    mask.lineTo(13, 45)
    mask.quadTo(13, 53, 21, 54)          # 左下圆角
    mask.lineTo(50, 33)
    mask.quadTo(56, 32, 50, 29)          # 右尖圆角
    mask.closeSubpath()
    p.setClipPath(mask)

    # 底: 中部青蓝
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(QColor(MID)))
    p.drawPath(mask)

    # 顶部亮青绿大弧
    top = QPainterPath()
    top.moveTo(13, 12)
    top.quadTo(26, 4, 40, 12)
    top.lineTo(54, 28)
    top.lineTo(54, 34)
    top.lineTo(13, 28)
    top.closeSubpath()
    p.setBrush(QBrush(QColor(TEAL)))
    p.drawPath(top)

    # 右竖青绿条
    side = QPainterPath()
    side.moveTo(44, 26)
    side.lineTo(55, 30)
    side.lineTo(55, 36)
    side.lineTo(44, 40)
    side.closeSubpath()
    p.setBrush(QBrush(QColor(SIDE)))
    p.drawPath(side)

    # 左下深青椭圆
    p.setBrush(QBrush(QColor(DEEP)))
    p.drawEllipse(QRectF(12, 36, 22, 22))

    # 中部横向青蓝叠层(压在深青之上)
    band = QPainterPath()
    band.moveTo(13, 38)
    band.quadTo(32, 32, 46, 38)
    band.lineTo(44, 46)
    band.quadTo(28, 42, 13, 46)
    band.closeSubpath()
    p.setBrush(QBrush(QColor(MID)))
    p.drawPath(band)

    # 中间白色弧形负形
    neg = QPainterPath()
    neg.moveTo(22, 25)
    neg.quadTo(36, 24, 47, 29)
    neg.quadTo(44, 37, 36, 37)
    neg.lineTo(25, 34)
    neg.closeSubpath()
    p.setBrush(QBrush(QColor(WHITE)))
    p.drawPath(neg)

    p.end()
    return img

# 大尺寸 + 列表实际尺寸 26 / 18
big = paint(256 / 64.0, 256)
i26 = paint(26 / 64.0, 26)
i18 = paint(18 / 64.0, 18)

out_dir = r'C:\Users\hu\Pictures\豆包'
paths = [
    (big, r'三角叠层_矢量复刻_256.png'),
    (i26, r'三角叠层_矢量复刻_26.png'),
    (i18, r'三角叠层_矢量复刻_18.png'),
]
for img, name in paths:
    img.save(os.path.join(out_dir, name))
print('saved')
