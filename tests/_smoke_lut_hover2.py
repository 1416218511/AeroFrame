# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
import numpy as np
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QEvent, QPoint
from PySide6.QtGui import QMouseEvent
import color_dialog

app = QApplication([])
h, w = 360, 640
base = np.zeros((h, w, 3), np.uint8)
for x in range(w):
    base[:, x, 0] = int(255 * x / w)
    base[:, x, 1] = int(128 * x / w)
    base[:, x, 2] = int(255 * (1 - x / w))

dlg = color_dialog.ColorDialog(base, {})
view = dlg.lut_combo.view()
print('mouseTracking:', view.hasMouseTracking())

def mean():
    pm = dlg.preview_label.pixmap(); img = pm.toImage()
    rs = gs = bs = n = 0
    for y in range(img.height()):
        for x in range(img.width()):
            c = img.pixelColor(x, y); rs += c.red(); gs += c.green(); bs += c.blue(); n += 1
    return (bs // n, gs // n, rs // n)

for i in range(dlg.lut_combo.count()):
    dlg._on_lut_hover(i)
    dlg._refresh_preview()
    print(f'hover idx {i}: {dlg.lut_combo.itemText(i)[:22]:22} BGR={mean()}')

# 模拟 eventFilter 鼠标移动到第 3 行, 不抛异常
rect = view.visualRect(view.model().index(3, 0))
mev = QMouseEvent(QEvent.MouseMove, QPoint(rect.center().x(), rect.center().y()),
                  QPoint(), Qt.LeftButton, Qt.NoButton, Qt.NoModifier)
dlg.eventFilter(view, mev)
dlg._refresh_preview()
print('after mouseMove row3 BGR=', mean(), 'cache=', len(dlg._lut_cache))
print('smoke ok')
