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

chk = w.chk_supplement
btn = w.btn_fill
print('chk x=', chk.x(), 'w=', chk.width(), 'right=', chk.x() + chk.width())
print('btn x=', btn.x(), 'w=', btn.width())
print('gap px=', btn.x() - (chk.x() + chk.width()))

w.grab().save(r'C:\Users\hu\Pictures\豆包\supp_rowgap_after.png')
print('DONE')
