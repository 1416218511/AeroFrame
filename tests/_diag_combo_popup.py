# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from dialogs import SupplementDialog

app = QApplication([])
dlg = SupplementDialog()

for name, combo in [('brand', dlg.brand_combo), ('body', dlg.body_combo), ('lens', dlg.lens_combo)]:
    print(name, 'count=', combo.count(), 'editable=', combo.isEditable())
    for i in range(min(combo.count(), 3)):
        print('   ', i, repr(combo.itemText(i)))

# 展开机型下拉, 检查视图项数与可见性
dlg.body_combo.showPopup()
view = dlg.body_combo.view()
print('body popup view count=', view.model().rowCount())
print('body popup visible=', view.isVisible())
dlg.body_combo.hidePopup()

# 切索尼
dlg.brand_combo.setCurrentIndex(4)
print('sony body count=', dlg.body_combo.count(), 'lens count=', dlg.lens_combo.count(), 'lens enabled=', dlg.lens_combo.isEnabled())
dlg.lens_combo.showPopup()
print('lens popup rows=', dlg.lens_combo.view().model().rowCount())
dlg.lens_combo.hidePopup()
print('DONE')
