# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
import numpy as np
from PySide6.QtWidgets import QApplication
import color_dialog

app = QApplication([])
h, w = 360, 640
base = np.zeros((h, w, 3), np.uint8)
for x in range(w):
    base[:, x, 0] = int(255 * x / w)
    base[:, x, 1] = int(128 * x / w)
    base[:, x, 2] = int(255 * (1 - x / w))

dlg = color_dialog.ColorDialog(base, {})
dlg.resize(1280, 760)
dlg.show()
app.processEvents()
pm = dlg.grab()
pm.save(r'C:\Users\hu\Pictures\豆包\_panel_compact.png')
print('saved', pm.width(), pm.height())
