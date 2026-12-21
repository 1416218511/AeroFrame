# -*- coding: utf-8 -*-
"""生成勾选框选中态蓝色对勾 check.png (16x16, 透明底)。"""
import os, sys
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PySide6.QtGui import QImage, QPainter, QPen, QColor, QPolygonF
from PySide6.QtCore import Qt, QPointF
from PySide6.QtWidgets import QApplication

app = QApplication.instance() or QApplication(sys.argv)

SIZE = 16
img = QImage(SIZE, SIZE, QImage.Format_ARGB32)
img.fill(Qt.transparent)

p = QPainter(img)
p.setRenderHint(QPainter.Antialiasing, True)
pen = QPen(QColor('#22B4C6'))
pen.setWidthF(2.2)
pen.setCapStyle(Qt.RoundCap)
pen.setJoinStyle(Qt.RoundJoin)
p.setPen(pen)
# 对勾: 左下 -> 右下低 -> 右上
poly = QPolygonF([QPointF(3.5, 8.6), QPointF(6.8, 11.6), QPointF(12.3, 4.6)])
p.drawPolyline(poly)
p.end()

out = os.path.join(ROOT, 'check.png')
img.save(out)
print('saved', out, os.path.getsize(out), 'bytes')
