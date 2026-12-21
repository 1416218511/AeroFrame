# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
import numpy as np
from PySide6.QtWidgets import QApplication
import color_dialog

app = QApplication([])
# 横屏测试帧 16:9
base = np.zeros((360, 640, 3), np.uint8)
for x in range(640):
    base[:, x, 0] = int(255 * x / 640)
    base[:, x, 1] = int(128 * x / 640)
    base[:, x, 2] = int(255 * (1 - x / 640))

dlg = color_dialog.ColorDialog(base, {})
dlg.show()
app.processEvents()
lab = dlg.preview_label
pm = lab.pixmap()
print('init label', lab.size().width(), lab.size().height(), '| pm', pm.width(), pm.height())
print('fills width/height:', pm.width() >= lab.width(), pm.height() >= lab.height())

# 模拟窗口拉大
dlg.resize(1100, 620)
app.processEvents()
pm2 = lab.pixmap()
print('resize label', lab.size().width(), lab.size().height(), '| pm', pm2.width(), pm2.height())
print('fills after resize:', pm2.width() >= lab.width(), pm2.height() >= lab.height())

# 导出截图
dlg.grab().save(r'C:\Users\hu\Pictures\豆包\_preview_fill.png')
print('ok')
