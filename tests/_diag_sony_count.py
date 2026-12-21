# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from dialogs import SupplementDialog, PRESET_BRANDS

app = QApplication([])
sony = next(b for b in PRESET_BRANDS if b['make'] == 'Sony')
fixed = [m for m, l in sony['bodies'] if l]
interchange = [m for m, l in sony['bodies'] if l is None]
print('sony total=', len(sony['bodies']), 'interchange=', len(interchange), 'fixed=', len(fixed))
for m, l in sony['bodies']:
    print('  ', m, '|', l or '-')

dlg = SupplementDialog()
dlg.brand_combo.setCurrentIndex(next(i for i, b in enumerate(PRESET_BRANDS) if b['make'] == 'Sony'))
print('body combo count=', dlg.body_combo.count(), 'lens count=', dlg.lens_combo.count())
# 抽查固定卡片锁定
idx = dlg.body_combo.findText('RX100 VII (DSC-RX100M7)')
dlg.body_combo.setCurrentIndex(idx)
print('fixed card lens=', dlg.lens_combo.currentText(), 'locked=', not dlg.lens_combo.isEnabled())
# 抽查可换机身镜头启用
idx = dlg.body_combo.findText('Alpha 7 III (ILCE-7M3)')
dlg.body_combo.setCurrentIndex(idx)
print('interchange lens enabled=', dlg.lens_combo.isEnabled(), 'lens options=', dlg.lens_combo.count())
print('DONE')
