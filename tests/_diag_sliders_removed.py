# -*- coding: utf-8 -*-
"""离屏诊断: 确认肤色保护/锐化/颗粒/褪色滑块已移除, 暗角保留。"""
import os
import sys

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)

import numpy as np
from PySide6.QtWidgets import QApplication
import coloring
from color_dialog import ColorDialog

app = QApplication([])

bgr = np.zeros((540, 960, 3), dtype=np.uint8)
dlg = ColorDialog(bgr, coloring.default_params())
keys = list(dlg._sliders.keys())
print('slider keys:', keys)

removed = ['skin_protect', 'sharpen', 'grain', 'fade']
for k in removed:
    assert k not in keys, f'应已移除: {k}'
assert 'vignette' in keys, '暗角应保留'

# 默认参数: 已删项保持 0, 管线不触发
p = coloring.default_params()
for k in removed:
    assert p.get(k, 0) == 0, f'{k} 默认应为 0'

# normalize 不回填已删项
n = coloring.normalize_params({'sharpen': 50, 'grain': 30, 'fade': 20, 'skin_protect': 40})
assert n['sharpen'] == 0 and n['grain'] == 0 and n['fade'] == 0, '旧预设已删项应被规整为 0'
assert n['vignette'] == 0

print('REMOVED-CHECK OK; 保留滑块:', [k for k in keys if k == 'vignette'])
