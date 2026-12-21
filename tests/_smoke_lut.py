import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, ROOT)
import numpy as np
from PySide6.QtWidgets import QApplication
from color_dialog import ColorDialog
import coloring

app = QApplication([])
rng = np.random.default_rng(2)
frame = rng.integers(40, 220, (120, 160, 3), dtype=np.uint8)
d = ColorDialog(frame, coloring.default_params())

c = d.lut_combo
print("items:", [c.itemText(i) for i in range(c.count())])
print("datas:", [c.itemData(i) for i in range(c.count())])

# 悬停到第 2 项(无, data='') -> 临时预览路径清空
d._on_lut_hover(1)
assert d._preview_lut_path == ''
# 模拟一个库项 data
d._lut_library.append('C:/fake/sample.cube')
d._reload_lut_combo()
print("after add items:", [c.itemText(i) for i in range(c.count())])
# 悬停库项
lib_idx = [i for i in range(c.count()) if c.itemData(i) == 'C:/fake/sample.cube'][0]
d._on_lut_hover(lib_idx)
assert d._preview_lut_path == 'C:/fake/sample.cube'
# 激活确认
d._on_lut_activated(lib_idx)
assert d.params['lut_path'] == 'C:/fake/sample.cube'
assert d._preview_lut_path == 'C:/fake/sample.cube'
# 激活"无"
d._on_lut_activated(1)
assert d.params['lut_path'] == ''
# 重置 LUT
d._on_reset_lut()
assert d.params['lut_path'] == '' and d._preview_lut_path == ''
print('SMOKE OK')
