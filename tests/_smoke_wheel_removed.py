import os, sys
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PySide6.QtWidgets import QApplication
import coloring
from color_dialog import ColorDialog

app = QApplication([])
frame = np.full((240, 320, 3), 120, np.uint8)
p = coloring.default_params()
dlg = ColorDialog(frame, p, None)

print('tabs count:', dlg.tabs.count())
for i in range(dlg.tabs.count()):
    print('  tab', i, dlg.tabs.tabText(i))

gp = dlg.get_params()
print('has wheels:', 'wheels' in gp)
print('has wheel_strength:', 'wheel_strength' in gp)
print('is_default:', coloring.params_is_default(gp))

# 旧预设 JSON 带 wheels 字段反序列化不应 KeyError
legacy = coloring.default_params()
legacy['wheels'] = {'shadow': {'h': 10, 's': 20},
                    'midtone': {'h': 0, 's': 0},
                    'highlight': {'h': -30, 's': 10}}
legacy['wheel_strength'] = 80
norm = coloring.normalize_params(legacy)
print('legacy normalize ok, keys:', sorted(norm.keys()))
print('SMOKE OK')
