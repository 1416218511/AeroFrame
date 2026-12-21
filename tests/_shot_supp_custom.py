# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
import theme as theme_mod
from dialogs import SupplementDialog

app = QApplication([])

theme_mod.apply_theme(app, 'light')
d = SupplementDialog(make='DJI', model='Mavic 3 Pro', lens='')
d.show()
app.processEvents()
d.grab().save(r'C:\Users\hu\Pictures\豆包\supp_custom_light.png')

theme_mod.apply_theme(app, 'dark')
d2 = SupplementDialog(make='Sony', model='Alpha 7 IV (ILCE-7M4)', lens='')
d2.show()
app.processEvents()
d2.grab().save(r'C:\Users\hu\Pictures\豆包\supp_custom_dark.png')
print('DONE')
