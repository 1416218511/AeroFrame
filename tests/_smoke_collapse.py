import os, sys, numpy as np
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI')
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout
from color_dialog import CollapsibleSection, CurveCanvas
import coloring

app = QApplication([])
canvas = CurveCanvas(coloring.default_params()['curves'], 'luma')
sec = CollapsibleSection('RGB曲线', True)
sec.body_layout.addWidget(canvas, 1)
top = QWidget()
lay = QVBoxLayout(top)
lay.addWidget(sec)
top.resize(400, 600)
top.show()
app.processEvents()
print('open  sec h=', sec.height(), 'sizeHint=', sec.sizeHint().height(), 'body sh=', sec.body.sizeHint().height())
sec.toggle()
app.processEvents()
print('closed sec h=', sec.height(), 'sizeHint=', sec.sizeHint().height(), 'body vis=', sec.body.isVisible())
sec.toggle()
app.processEvents()
print('reopen sec h=', sec.height(), 'sizeHint=', sec.sizeHint().height(), 'body sh=', sec.body.sizeHint().height())
