# -*- coding: utf-8 -*-
import os, sys
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
import numpy as np
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QPoint, QPointF, Qt
from PySide6.QtGui import QMouseEvent
import coloring
from color_dialog import ColorDialog

app = QApplication([])
frame = np.full((240, 320, 3), 120, np.uint8)
dlg = ColorDialog(frame, coloring.default_params(), None)
dlg.show()
app.processEvents()

assert hasattr(dlg, '_title_bar'), 'no title bar'
assert hasattr(dlg, '_win_min') and hasattr(dlg, '_win_max') and hasattr(dlg, '_win_close')
print('title bar + 3 win buttons: OK')

# 最大化 / 还原切换不报错
dlg._toggle_maximize(); app.processEvents()
print('maximized after 1st toggle:', dlg.isMaximized())
dlg._toggle_maximize(); app.processEvents()
print('maximized after 2nd toggle:', dlg.isMaximized())

# 标题栏拖拽移动
tb = dlg._title_bar
pos = tb.mapTo(dlg, QPoint(tb.width() // 2, tb.height() // 2))
dlg.mousePressEvent(QMouseEvent(QMouseEvent.Type.MouseButtonPress, QPointF(pos),
                               Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
start = dlg.pos()
dlg.mouseMoveEvent(QMouseEvent(QMouseEvent.Type.MouseMove, QPointF(pos + QPoint(30, 20)),
                                Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
app.processEvents()
print('pos start:', start, 'after drag:', dlg.pos())
dlg.mouseReleaseEvent(QMouseEvent(QMouseEvent.Type.MouseButtonRelease, QPointF(pos),
                                  Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))

# 关闭
dlg.reject()
print('FRAMELESS SMOKE OK')
