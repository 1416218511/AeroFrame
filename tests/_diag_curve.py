# -*- coding: utf-8 -*-
"""离屏诊断: 曲线画布交互写回链路 — 加点/拖拽/切通道/管线应用。"""
import os
import sys

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)

import numpy as np
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication

import coloring
from color_dialog import ColorDialog

app = QApplication.instance() or QApplication([])

frame = np.full((120, 160, 3), 120, dtype=np.uint8)
p = coloring.default_params()
p['enabled'] = True
dlg = ColorDialog(frame, p, None)
dlg.show()
app.processEvents()

cv = dlg._curve_canvas
print('canvas size:', cv.width(), cv.height(), 'channel:', cv.channel)
print('initial curves:', dlg.params['curves'])


def press(cx, cy, button=Qt.LeftButton, dbl=False):
    t = QMouseEvent.Type.MouseButtonDblClick if dbl else QMouseEvent.Type.MouseButtonPress
    return QMouseEvent(t, QPointF(cx, cy), button, button, Qt.NoModifier)


def move(cx, cy):
    return QMouseEvent(QMouseEvent.Type.MouseMove, QPointF(cx, cy), Qt.LeftButton,
                       Qt.LeftButton, Qt.NoModifier)


# 1) 单击空白处加点 (新交互: 单击即加点并进入拖拽)
cv.mousePressEvent(press(cv.width() * 0.5, cv.height() * 0.4))
cv.mouseReleaseEvent(QMouseEvent(QMouseEvent.Type.MouseButtonRelease, QPointF(0, 0),
                                 Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
app.processEvents()
pts = dlg.params['curves']['luma']
print('1 单击空白加点后 luma 点数:', len(pts), pts)
assert len(pts) >= 3, '单击空白应在空白处新增控制点'

# 2) 拖拽刚加的点到右上
cv.mousePressEvent(press(cv.width() * 0.5, cv.height() * 0.4))
cv.mouseMoveEvent(move(cv.width() * 0.7, cv.height() * 0.3))
cv.mouseReleaseEvent(QMouseEvent(QMouseEvent.Type.MouseButtonRelease, QPointF(0, 0),
                                 Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
app.processEvents()
pts = dlg.params['curves']['luma']
print('2 拖拽后 luma 点数:', len(pts), '中间点:', pts[1])
assert pts[1][0] > 100 and pts[1][1] > 100, '拖拽的中间点应移到右上'

# 3) 切到 R 通道, 加一个点, 确认不污染 luma
dlg._on_channel('r')
print('3 切通道后 canvas.channel:', cv.channel)
cv.mouseDoubleClickEvent(press(cv.width() * 0.4, cv.height() * 0.6, dbl=True))
app.processEvents()
print('   r 点数:', len(dlg.params['curves']['r']), ' luma 点数:', len(dlg.params['curves']['luma']))
assert len(dlg.params['curves']['r']) == 3, 'R 通道应独立加点'
assert len(dlg.params['curves']['luma']) >= 3, '切通道不应清空 luma'

# 4) 管线应用: R 通道下压曲线, 灰帧 R 均值应下降; 亮度提亮曲线, 整体均值应上升
p2 = coloring.default_params()
p2['enabled'] = True
p2['curves']['r'] = [[0, 0], [128, 40], [255, 255]]
out_r = coloring.apply_color(frame, p2)
print('4a R下压曲线 输出 R 通道均值:', round(out_r[:, :, 2].mean(), 2), '(原图 120)')
assert out_r[:, :, 2].mean() < 90, 'R 通道曲线应压暗红色'

p3 = coloring.default_params()
p3['enabled'] = True
p3['curves']['luma'] = [[0, 0], [128, 200], [255, 255]]
out_l = coloring.apply_color(frame, p3)
print('4b 亮度提亮曲线 输出均值:', round(out_l.mean(), 2), '(原图 120)')
assert out_l.mean() > 140, '亮度曲线应提亮画面'

assert np.isfinite(out_r.astype(np.float32)).all() and np.isfinite(out_l.astype(np.float32)).all()

print('CURVE DIAG OK')
