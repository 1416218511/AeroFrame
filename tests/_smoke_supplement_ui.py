# -*- coding: utf-8 -*-
"""信息补充控件主界面冒烟: 控件存在 / 默认值 / 设置往返 / 弹窗构造回填。"""
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)

from PySide6.QtCore import QSettings
from mov_gps_exporter import create_app, ORG_NAME, APP_NAME
from dialogs import SupplementDialog

app, w = create_app()

# 控件与方法存在
assert hasattr(w, 'chk_supplement'), '缺少 chk_supplement 控件'
assert hasattr(w, 'btn_fill'), '缺少 btn_fill 按钮'
assert hasattr(w, 'open_supplement'), '缺少 open_supplement 方法'

# 默认未勾选、补充值为空
assert w.chk_supplement.isChecked() is False, '默认不应勾选补充信息'
assert w.supp_make == '' and w.supp_model == '' and w.supp_lens == '', '默认补充值应为空'
print('默认状态 OK: 未勾选, 补充值为空')

# 模拟填写 + 勾选, 保存设置
w.supp_make = 'DJI'
w.supp_model = 'Mavic 3 Pro'
w.supp_lens = '24mm f/2.8'
w.chk_supplement.setChecked(True)
w._save_settings()

q = QSettings(ORG_NAME, APP_NAME)
assert str(q.value('supp_enabled')).lower() in ('true', '1', 'yes'), q.value('supp_enabled')
assert q.value('supp_make') == 'DJI'
assert q.value('supp_model') == 'Mavic 3 Pro'
assert q.value('supp_lens') == '24mm f/2.8'
print('设置往返 OK: supp_enabled / make / model / lens 已保存')

# 弹窗构造与回填
d = SupplementDialog(w, w.supp_make, w.supp_model, w.supp_lens)
assert d.values() == ('DJI', 'Mavic 3 Pro', '24mm f/2.8'), d.values()
print('弹窗回填 OK:', d.values())

w.close()
q.clear()
print('SUPPLEMENT UI SMOKE OK')
