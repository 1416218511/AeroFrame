# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
import numpy as np
import cv2
from PySide6.QtWidgets import QApplication
import color_dialog, coloring

app = QApplication([])

# 渐变测试图(BGR)
h, w = 360, 640
base = np.zeros((h, w, 3), np.uint8)
for x in range(w):
    base[:, x, 0] = int(255 * x / w)
    base[:, x, 1] = int(128 * x / w)
    base[:, x, 2] = int(255 * (1 - x / w))

dlg = color_dialog.ColorDialog(base, {})
print('combo count:', dlg.lut_combo.count())
for i in range(dlg.lut_combo.count()):
    print(i, '|', dlg.lut_combo.itemText(i), '|', repr(dlg.lut_combo.itemData(i)))

def mean_pix():
    pm = dlg.preview_label.pixmap()
    img = pm.toImage()
    rs = gs = bs = n = 0
    for y in range(img.height()):
        for x in range(img.width()):
            c = img.pixelColor(x, y)
            rs += c.red(); gs += c.green(); bs += c.blue(); n += 1
    return (bs // n, gs // n, rs // n, n)

# 基线(无 LUT)
dlg._refresh_preview()
print('baseline BGR mean:', mean_pix())

# 直接调 load 验证可解析
p0 = dlg.lut_combo.itemData(2)
lut = coloring.load_cube_lut(p0)
print('load lut non-None:', lut is not None, 'path:', p0)

# 模拟悬停到 index 2
dlg._on_lut_hover(2)
dlg._refresh_preview()
print('after hover idx2 BGR mean:', mean_pix())
print('cache keys:', list(dlg._lut_cache.keys()))

# 悬停到无 LUT(index 1)
dlg._on_lut_hover(1)
dlg._refresh_preview()
print('after hover none BGR mean:', mean_pix())
