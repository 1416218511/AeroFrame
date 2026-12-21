# -*- coding: utf-8 -*-
"""临时: 圆角三角叠层占位图标, 软件青绿->青蓝邻近色系候选。"""
import os, sys
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI')
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import (QImage, QPainter, QColor, QBrush, QPainterPath,
                           QPolygonF, QFont)
from PySide6.QtWidgets import QApplication

app = QApplication([])

# 软件邻近色
TEAL = '#34D5CC'   # 青绿(亮)
CYAN = '#27BCD9'   # 青蓝
ACC  = '#22B4C6'
DEEP = '#13688A'   # 深青蓝
NAVY = '#0E4E66'
CARD = '#eef0f2'

def tri_path():
    p = QPainterPath()
    p.moveTo(19, 11)
    p.lineTo(53, 32)
    p.lineTo(19, 53)
    p.closeSubpath()
    return p

def base(p, path, main):
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(QColor(main)))
    p.drawPath(path)

def v_a(p):
    # 三段邻近: 顶青绿 / 中青蓝 / 底深青
    path = tri_path()
    base(p, path, CYAN)
    p.setClipPath(path)
    # 上部亮青绿弧
    p.setBrush(QBrush(QColor(TEAL)))
    p.drawEllipse(QRectF(6, -6, 40, 34))
    # 左下深青弧
    p.setBrush(QBrush(QColor(DEEP)))
    p.drawEllipse(QRectF(6, 30, 34, 34))
    # 右下青蓝加深
    p.setBrush(QBrush(QColor(ACC)))
    p.drawEllipse(QRectF(28, 26, 30, 30))

def v_b(p):
    # 同色系明暗叠层: 浅青蓝 -> 深青蓝
    path = tri_path()
    base(p, path, CYAN)
    p.setClipPath(path)
    p.setBrush(QBrush(QColor('#5FD6E6')))
    p.drawEllipse(QRectF(6, -6, 40, 30))
    p.setBrush(QBrush(QColor(NAVY)))
    p.drawEllipse(QRectF(8, 32, 34, 34))
    p.setBrush(QBrush(QColor(DEEP)))
    p.drawEllipse(QRectF(30, 28, 28, 28))

def v_c(p):
    # 青绿->青蓝->深蓝 三段
    path = tri_path()
    base(p, path, TEAL)
    p.setClipPath(path)
    p.setBrush(QBrush(QColor(CYAN)))
    p.drawEllipse(QRectF(20, 18, 34, 30))
    p.setBrush(QBrush(QColor(DEEP)))
    p.drawEllipse(QRectF(6, 30, 30, 34))

VARIANTS = [('A', v_a), ('B', v_b), ('C', v_c)]
CELL = 170
PAD = 30
W = CELL * len(VARIANTS)
H = CELL + 34
img = QImage(W, H, QImage.Format_ARGB32)
img.fill(QColor(CARD))
p = QPainter(img)
p.setRenderHint(QPainter.Antialiasing, True)
for i, (name, fn) in enumerate(VARIANTS):
    p.save()
    p.translate(i * CELL + PAD, PAD)
    p.scale((CELL - 2 * PAD) / 64.0, (CELL - 2 * PAD) / 64.0)
    fn(p)
    p.restore()
    p.setPen(QColor(DEEP))
    p.setFont(QFont('Microsoft YaHei', 12))
    p.drawText(QRectF(i * CELL, CELL - 4, CELL, 30), Qt.AlignCenter, name)
p.end()

out = r'C:\Users\hu\Pictures\豆包\三角叠层_软件配色.png'
img.save(out)
print('SAVED', out)
