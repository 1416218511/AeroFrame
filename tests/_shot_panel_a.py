# -*- coding: utf-8 -*-
import os, sys
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
import numpy as np
from PySide6.QtWidgets import QApplication
import coloring
from color_dialog import ColorDialog

app = QApplication.instance() or QApplication([])
frame = np.full((240, 320, 3), 120, dtype=np.uint8)
p = coloring.default_params()
dlg = ColorDialog(frame, p, None)
dlg.resize(1280, 760)
dlg.show()
app.processEvents()

# 基础页
dlg.tabs.setCurrentIndex(0)
app.processEvents()

out = r'C:\Users\hu\Pictures\豆包\color_panel_A_preview.png'
dlg.grab().save(out)
print('saved', out)
