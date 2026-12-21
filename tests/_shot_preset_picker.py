# -*- coding: utf-8 -*-
"""离屏抓取补充弹窗实际 UI 效果图。"""
import os
import sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QSettings
from dialogs import SupplementDialog
import theme as theme_mod

_q = QSettings("WorkBuddy", "DJI MOV-TO-PIC EXPORT")
_orig_theme = _q.value("theme", "light")
_q.setValue("theme", "dark")  # 临时强制深色核对

app = QApplication([])
theme_mod.apply_theme(app, "dark")  # 应用全局主题 QSS, 与真实主程序一致
dlg = SupplementDialog()
dlg.show()
app.processEvents()
out = r'C:\Users\hu\Pictures\豆包\supplement_picker_ui.png'
dlg.grab().save(out)
print('saved:', out)

# 切到索尼再抓一张可换镜头状态
dlg.brand_combo.setCurrentIndex(4)
dlg.body_combo.setCurrentIndex(0)
dlg.lens_combo.setCurrentIndex(2)
app.processEvents()
out2 = r'C:\Users\hu\Pictures\豆包\supplement_picker_ui_sony.png'
dlg.grab().save(out2)
print('saved:', out2)

_q.setValue("theme", _orig_theme)  # 还原本机主题偏好
