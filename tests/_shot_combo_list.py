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

dlg.body_combo.showPopup()
app.processEvents()
view = dlg.body_combo.view()
view.grab().save(r'C:\Users\hu\Pictures\豆包\combo_list_body.png')
dlg.body_combo.hidePopup()

dlg.brand_combo.setCurrentIndex(4)
app.processEvents()
dlg.lens_combo.showPopup()
app.processEvents()
dlg.lens_combo.view().grab().save(r'C:\Users\hu\Pictures\豆包\combo_list_lens.png')
dlg.lens_combo.hidePopup()
print('DONE')
