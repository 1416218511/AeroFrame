# -*- coding: utf-8 -*-
"""离屏预览: 放大后的占位图标在两种容器内的实际大小。"""
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtGui import QColor, QPainter, QImage
from menu_icons import menu_icon

app = QApplication([])
icon = menu_icon('ico_camera')

def render(cw, ch, icon_px, bg):
    canvas = QImage(cw, ch, QImage.Format_ARGB32)
    canvas.fill(QColor(bg))
    p = QPainter(canvas)
    pm = icon.pixmap(icon_px, icon_px)
    x = (cw - pm.width()) // 2
    y = (ch - pm.height()) // 2
    p.drawPixmap(x, y, pm)
    p.end()
    return canvas

# 列表缩略 96x54, 图标 38; 网格封面 160x84, 图标 44
list_card = render(96, 54, 38, '#2b3540')
grid_card = render(160, 84, 44, '#2b3540')

# 拼一张对比图
W, H = 280, 160
out = QImage(W, H, QImage.Format_ARGB32)
out.fill(QColor('#1c242c'))
p = QPainter(out)
p.drawImage(10, 10, list_card)
p.drawImage(110, 30, grid_card)
p.end()
out.save(r'C:\Users\hu\Pictures\豆包\_size_preview.png')
print('saved')
