# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from dialogs import SupplementDialog
import theme as theme_mod

app = QApplication([])
theme_mod.apply_theme(app, 'light')
dlg = SupplementDialog()
dlg.show()
app.processEvents()
dlg.grab().save(r'C:\Users\hu\Pictures\豆包\combo_closed_light.png')

theme_mod.apply_theme(app, 'dark')
dlg2 = SupplementDialog()
dlg2.show()
app.processEvents()
dlg2.grab().save(r'C:\Users\hu\Pictures\豆包\combo_closed_dark.png')
print('DONE')
