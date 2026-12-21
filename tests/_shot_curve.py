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
frame = np.full((120, 160, 3), 120, dtype=np.uint8)
p = coloring.default_params()
dlg = ColorDialog(frame, p, None)
dlg.resize(1280, 760)
dlg.show()
app.processEvents()

# 切到曲线页 (basic/hsl/curve/wheel)
dlg.tabs.setCurrentIndex(2)
app.processEvents()

out = r'C:\Users\hu\Pictures\豆包\curve_page_preview.png'
dlg.grab().save(out)
print('saved', out)
