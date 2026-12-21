# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
import theme as theme_mod
from dialogs import SupplementDialog

app = QApplication([])
theme_mod.apply_theme(app, 'light')

def check(name, cond):
    print(('PASS' if cond else 'FAIL'), name)
    return cond

ok = True

# 1) 默认弹窗: 品牌/机身/镜头均可编辑, 默认品牌机身列表已填充
d = SupplementDialog()
ok &= check('brand editable', d.brand_combo.isEditable())
ok &= check('body editable', d.body_combo.isEditable())
ok &= check('lens editable', d.lens_combo.isEditable())
ok &= check('default bodies populated', d.body_combo.count() > 0)
ok &= check('default lens enabled', d.lens_combo.isEnabled())

# 2) 预设 DJI 固定镜头: 自动带入固定镜头, 不锁死, 可手动改并保留
d2 = SupplementDialog(make='DJI', model='Mavic 3 Pro', lens='')
ok &= check('DJI model restored', d2.body_combo.currentText() == 'Mavic 3 Pro')
ok &= check('fixed lens auto-filled', d2.lens_combo.currentText() == 'Hasselblad L2D-20c')
ok &= check('fixed lens NOT disabled', d2.lens_combo.isEnabled())
d2.lens_combo.setCurrentText('custom manual lens')
ok &= check('fixed lens override kept', d2.lens_combo.currentText() == 'custom manual lens')

# 3) 自定义品牌: 触发手输信号后填厂商/机身/镜头, 不被联动清空
d3 = SupplementDialog()
d3.brand_combo.lineEdit().setText('Hasselblad')
d3.brand_combo.lineEdit().textEdited.emit('Hasselblad')
d3.body_combo.setCurrentText('X2D 100C')
d3.lens_combo.setCurrentText('XCD 55V')
make, model, lens = d3.values()
ok &= check('custom make kept', make == 'Hasselblad')
ok &= check('custom model kept', model == 'X2D 100C')
ok &= check('custom lens kept', lens == 'XCD 55V')

# 4) 回填: 历史自定义厂商/机型/镜头原样保留
d4 = SupplementDialog(make='Hasselblad', model='X2D 100C', lens='XCD 55V')
make, model, lens = d4.values()
ok &= check('restore custom make', make == 'Hasselblad')
ok &= check('restore custom model', model == 'X2D 100C')
ok &= check('restore custom lens', lens == 'XCD 55V')

# 5) 回填: 已知品牌机身, 可换镜头默认留空
d5 = SupplementDialog(make='Sony', model='Alpha 7 IV (ILCE-7M4)', lens='')
ok &= check('restore Sony brand', d5.brand_combo.currentData() is not None)
ok &= check('restore Sony model', d5.body_combo.currentText().startswith('Alpha 7 IV'))
ok &= check('interchangeable lens empty', d5.lens_combo.currentText() == '')

# 6) 从自定义品牌切回预设品牌: 标志复位, 机身/镜头按预设重建
d6 = SupplementDialog()
d6.brand_combo.lineEdit().textEdited.emit('MyBrand')
idx = d6.brand_combo.findText('索尼 Sony')
d6.brand_combo.setCurrentIndex(idx)
ok &= check('switch back preset resets custom flag', not d6._brand_custom)
ok &= check('switch back Sony bodies populated', d6.body_combo.count() > 0)

print('ALL PASS' if ok else 'HAS FAIL')
sys.exit(0 if ok else 1)
