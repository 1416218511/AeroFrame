# -*- coding: utf-8 -*-
"""生成下拉框向下三角箭头 arrow_down.png (12x12, 透明底, 中性灰)。"""
import os, sys
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PySide6.QtGui import QImage, QPainter, QColor, QPolygonF
from PySide6.QtCore import Qt, QPointF
from PySide6.QtWidgets import QApplication

app = QApplication.instance() or QApplication(sys.argv)

SIZE = 12
img = QImage(SIZE, SIZE, QImage.Format_ARGB32)
img.fill(Qt.transparent)

p = QPainter(img)
p.setRenderHint(QPainter.Antialiasing, True)
p.setBrush(QColor('#8A9BAB'))
p.setPen(Qt.NoPen)
poly = QPolygonF([QPointF(3.0, 4.0), QPointF(9.0, 4.0), QPointF(6.0, 8.2)])
p.drawPolygon(poly)
p.end()

out = os.path.join(ROOT, 'arrow_down.png')
img.save(out)
print('saved', out, os.path.getsize(out), 'bytes')
