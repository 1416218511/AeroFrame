# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from PySide6.QtWidgets import QApplication
import mov_gps_exporter as m

app = QApplication([])
w = m.MainWindow()
w.resize(1280, 860)
w.show()
app.processEvents()

before = w.isVisible()

# 造一帧假 BGR 图, 直接构造调色窗(等价于 open_color_dialog 打开后的状态)
frame = np.zeros((36, 64, 3), dtype=np.uint8)
dlg = m.ColorDialog(frame, w.color_params, w)
app.processEvents()

checks = [
    ('主窗口打开前可见', before),
    ('调色窗打开后主窗口仍可见(未被 hide)', w.isVisible()),
    ('调色窗自身可见', dlg.isVisible()),
    ('主窗口未被最小化', not w.isMinimized()),
]

dlg.reject()
app.processEvents()
checks.append(('关闭调色后主窗口仍可见', w.isVisible()))

ok = True
for name, passed in checks:
    print(('PASS' if passed else 'FAIL'), name)
    ok = ok and passed

w.close()
app.quit()
print('ALL PASS' if ok else 'HAS FAIL')
