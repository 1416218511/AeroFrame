# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
import coloring
from color_dialog import CurveCanvas

app = QApplication([])
curves = {ch: [[0, 0], [255, 255]] for ch in coloring.CURVE_CHANNELS}
curves['luma'] = [[0, 0], [90, 120], [170, 175], [255, 255]]
c = CurveCanvas(curves, 'luma')
c.resize(360, 290)
c.show()
app.processEvents()
c.grab().save(r'C:\Users\hu\Pictures\豆包\curve_smooth.png')
print('DONE')
