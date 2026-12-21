# -*- coding: utf-8 -*-
"""离屏冒烟: 三档预览画质(原/清晰/流畅)源帧尺寸、切档刷新、设置记忆。"""
import os
import sys

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)

import numpy as np
from PySide6.QtWidgets import QApplication
import coloring
from color_dialog import ColorDialog

app = QApplication([])

h, w = 1080, 1920
xx = np.linspace(0, 255, w, dtype=np.uint8)
yy = np.linspace(0, 255, h, dtype=np.uint8)
bx = np.ascontiguousarray(np.broadcast_to(np.linspace(0, 255, w), (h, w)))
by = np.ascontiguousarray(np.broadcast_to(np.linspace(0, 255, h)[:, None], (h, w)))
bgr = np.dstack([bx, by, (bx + by) // 2]).astype(np.uint8)

dlg = ColorDialog(bgr, coloring.default_params())


def dim(a):
    return (a.shape[1], a.shape[0])


print('original', dim(dlg._original))
print('half    ', dim(dlg._preview_half))
print('quarter ', dim(dlg._preview_quarter))
assert dim(dlg._original) == (1920, 1080)
assert abs(dim(dlg._preview_half)[0] - 960) <= 1 and abs(dim(dlg._preview_half)[1] - 540) <= 1
assert abs(dim(dlg._preview_quarter)[0] - 480) <= 1 and abs(dim(dlg._preview_quarter)[1] - 270) <= 1

print('fab text:', dlg.q_fab.text())
print('menu items:', len(dlg._q_items))
assert len(dlg._q_items) == 3

for q in ['original', 'clear', 'smooth']:
    dlg._on_quality_picked(q)
    assert dlg._preview_pm is not None and not dlg._preview_pm.isNull(), q
    saved = dlg._settings.value('color_preview_quality')
    print(q, 'pm', dlg._preview_pm.width(), 'x', dlg._preview_pm.height(), 'saved=', saved)
    assert saved == q

print('SMOKE OK')
