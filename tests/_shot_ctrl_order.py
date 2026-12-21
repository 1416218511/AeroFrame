# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
import theme as theme_mod
import mov_gps_exporter as m

app = QApplication([])
theme_mod.apply_theme(app, 'light')
w = m.MainWindow()
w.resize(1280, 860)
w.show()
app.processEvents()

# 从 play_btn 父级布局里按 x 坐标读出三键顺序
parent = w.play_btn.parentWidget()
lay = parent.layout()
btns = [w.play_btn]
for i in range(lay.count()):
    it = lay.itemAt(i).widget()
    if it is not None and it is not w.play_btn and it.__class__.__name__ == 'QPushButton':
        btns.append(it)
btns.sort(key=lambda b: b.x())
for b in btns:
    print(b.x(), repr(b.text()))

w.grab().save(r'C:\Users\hu\Pictures\豆包\ctrl_order_after.png')
print('DONE')
