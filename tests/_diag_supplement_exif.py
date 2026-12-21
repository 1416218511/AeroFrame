# -*- coding: utf-8 -*-
"""信息补充(厂商/型号/镜头型号) EXIF 写入与弹窗回填离屏回归。"""
import os, sys, tempfile
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

import cv2
import numpy as np
import piexif
import mov_gps_exporter as M
from PySide6.QtWidgets import QApplication

app = QApplication.instance() or QApplication(sys.argv)

# 1. 构造无 GPS/无拍摄时间的 cue, 带补充字段
cue = M.Cue(start=0, end=1000, body='x', lat=None, lon=None)
data = M.build_exif_bytes(cue, 'N', 'E', '',
                          make='DJI', model='Mavic 3 Pro', lens='24mm f/2.8')
ex = piexif.load(data)
make = ex['0th'].get(piexif.ImageIFD.Make, b'').decode('utf-8', 'replace')
model = ex['0th'].get(piexif.ImageIFD.Model, b'').decode('utf-8', 'replace')
lens = ex['Exif'].get(piexif.ExifIFD.LensModel, b'').decode('utf-8', 'replace')
assert make == 'DJI', f'Make 不符: {make!r}'
assert model == 'Mavic 3 Pro', f'Model 不符: {model!r}'
assert lens == '24mm f/2.8', f'LensModel 不符: {lens!r}'
print('build bytes 补充字段 OK:', make, '/', model, '/', lens)

# 2. 空补充值不应写入对应字段
data0 = M.build_exif_bytes(cue, 'N', 'E', '')
ex0 = piexif.load(data0)
assert piexif.ImageIFD.Make not in ex0['0th'], '空 Make 不应写入'
assert piexif.ImageIFD.Model not in ex0['0th'], '空 Model 不应写入'
assert piexif.ExifIFD.LensModel not in ex0['Exif'], '空 LensModel 不应写入'
print('空补充值不写入 OK')

# 3. 落盘 JPG/PNG 后读回校验
tmp = tempfile.mkdtemp()
for fmt, ext in (('jpg', '.jpg'), ('png', '.png')):
    img = np.full((64, 64, 3), 120, dtype=np.uint8)
    path = os.path.join(tmp, 'supp' + ext)
    cv2.imwrite(path, img)
    M.write_exif(path, cue, 'N', 'E', fmt, '', 'DJI', 'Mavic 3 Pro', '24mm f/2.8')
    back = M._exif_dict(path)
    m = back['0th'].get(piexif.ImageIFD.Make, b'').decode('utf-8', 'replace')
    d = back['0th'].get(piexif.ImageIFD.Model, b'').decode('utf-8', 'replace')
    l = back['Exif'].get(piexif.ExifIFD.LensModel, b'').decode('utf-8', 'replace')
    assert (m, d, l) == ('DJI', 'Mavic 3 Pro', '24mm f/2.8'), f'{fmt} 读回不符: {(m, d, l)}'
    print(fmt, '落盘读回 OK:', m, '/', d, '/', l)

# 4. 弹窗构造与回填
from dialogs import SupplementDialog
dlg = SupplementDialog(None, 'DJI', 'Mavic 3 Pro', '24mm f/2.8')
mv, md, lv = dlg.values()
assert (mv, md, lv) == ('DJI', 'Mavic 3 Pro', '24mm f/2.8'), f'回填不符: {(mv, md, lv)}'
print('弹窗回填 OK:', mv, '/', md, '/', lv)

print('SUPPLEMENT EXIF CHECK OK')
