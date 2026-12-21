# -*- coding: utf-8 -*-
"""离屏验证补充弹窗的品牌/机型/镜头联动与 values() 回填。"""
import os
import sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from dialogs import SupplementDialog, PRESET_BRANDS

app = QApplication([])

# 1) 默认实例化
dlg = SupplementDialog()
brands = [b['label'] for b in PRESET_BRANDS]
print('brands:', brands)
print('default make/model/lens:', dlg.values())

# 2) 切到索尼(可换镜头): 镜头应启用且为空
sony_idx = next(i for i, b in enumerate(PRESET_BRANDS) if b['make'] == 'Sony')
dlg.brand_combo.setCurrentIndex(sony_idx)
print('sony body count:', dlg.body_combo.count())
print('sony lens enabled/empty:', dlg.lens_combo.isEnabled(), repr(dlg.lens_combo.currentText()))
# 选一支镜头
dlg.lens_combo.setCurrentIndex(2)  # FE 24-70mm F2.8 GM II
make, model, lens = dlg.values()
print('sony picked ->', make, '|', model, '|', lens)

# 3) 切回 DJI 无人机固定镜头机型: 镜头锁定并填入固定镜头
dji_idx = next(i for i, b in enumerate(PRESET_BRANDS) if b['label'] == 'DJI 无人机')
dlg.brand_combo.setCurrentIndex(dji_idx)
idx = dlg.body_combo.findText('Mavic 3 Pro')
dlg.body_combo.setCurrentIndex(idx)
make, model, lens = dlg.values()
print('dji fixed ->', make, '|', model, '|', lens, '| lens locked:', not dlg.lens_combo.isEnabled())

# 4) 回填旧数据
dlg2 = SupplementDialog(None, 'Sony', 'ZV-E10', 'FE 50mm F1.8')
print('restore ->', dlg2.values())
assert dlg2.values() == ('Sony', 'ZV-E10', 'FE 50mm F1.8'), dlg2.values()

# 5) 未知 make/model 手输回填不崩
dlg3 = SupplementDialog(None, 'DJI', 'Custom Drone', '')
print('custom ->', dlg3.values())

print('SMOKE OK')
