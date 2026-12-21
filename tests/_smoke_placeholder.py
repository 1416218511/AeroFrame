# -*- coding: utf-8 -*-
"""离屏冒烟: 验证 ico_camera 走位图加载, 主体青蓝、非空非黑。"""
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage
from menu_icons import menu_icon

app = QApplication([])
icon = menu_icon('ico_camera')
for size in (18, 26):
    pm = icon.pixmap(size, size)
    img = pm.toImage()
    w, h = img.width(), img.height()
    rs, gs, bs, n = 0, 0, 0, 0
    for y in range(h):
        for x in range(w):
            c = img.pixelColor(x, y)
            if c.alpha() > 128:
                rs += c.red(); gs += c.green(); bs += c.blue(); n += 1
    print(f'size={size} px={w}x{h} opaque={n} BGR=({bs//max(n,1)},{gs//max(n,1)},{rs//max(n,1)}) null={pm.isNull()}')
    assert n > 20, '主体像素过少'
    assert not pm.isNull()

# 导出 26px 预览图(深灰底模拟列表背景)供肉眼核对
pm = icon.pixmap(26, 26)
canvas = QImage(26, 26, QImage.Format_ARGB32)
from PySide6.QtGui import QPainter, QColor
canvas.fill(QColor('#2b3540'))
p = QPainter(canvas)
p.drawPixmap(0, 0, pm)
p.end()
canvas.save(r'C:\Users\hu\Pictures\豆包\_smoke_placeholder_26.png')
print('smoke ok')
