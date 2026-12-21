# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPixmap, QColor, QPainter
from menu_icons import menu_icon

app = QApplication([])
icon = menu_icon('ico_palette')
sizes = [16, 20, 24, 32, 48]

def render(bg, out):
    c = QPixmap(560, 130)
    c.fill(QColor(bg))
    p = QPainter(c)
    x = 24
    for s in sizes:
        pm = icon.pixmap(s, s)
        p.drawPixmap(x, (130 - s) // 2, pm)
        x += 104
    p.end()
    c.save(out)

render('#F2F7F9', r'C:\Users\hu\Pictures\豆包\palette_icon_light.png')
render('#101A23', r'C:\Users\hu\Pictures\豆包\palette_icon_dark.png')
print('DONE')
