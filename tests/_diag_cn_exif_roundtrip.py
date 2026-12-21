# -*- coding: utf-8 -*-
"""中文补充信息 EXIF 编码往返回归: GBK 写入 / 容错读回 / 兼容旧 UTF-8 图。"""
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

cue = M.Cue(start=0, end=1000, body='x', lat=None, lon=None)
MAKE, MODEL, LENS, COPY = '大疆', '御3 Pro', '大疆广角镜头', '© 航拍工作室 2026'
COPY_EXPECT = '(c) 航拍工作室 2026'

# 1. 构造 bytes 后读回, 容错解码应还原中文
data = M.build_exif_bytes(cue, 'N', 'E', COPY, MAKE, MODEL, LENS)
ex = piexif.load(data)
got_make = M._exif_text_str(ex['0th'].get(piexif.ImageIFD.Make, b''))
got_model = M._exif_text_str(ex['0th'].get(piexif.ImageIFD.Model, b''))
got_lens = M._exif_text_str(ex['Exif'].get(piexif.ExifIFD.LensModel, b''))
got_copy = M._exif_text_str(ex['0th'].get(piexif.ImageIFD.Copyright, b''))
assert (got_make, got_model, got_lens, got_copy) == (MAKE, MODEL, LENS, COPY_EXPECT), \
    f'build 读回不符: {(got_make, got_model, got_lens, got_copy)}'
print('build bytes 中文 OK:', got_make, '/', got_model, '/', got_lens, '/', got_copy)

# 2. 落盘 JPG / PNG 后经 summary 容错读回
tmp = tempfile.mkdtemp()
for fmt, ext in (('jpg', '.jpg'), ('png', '.png')):
    img = np.full((64, 64, 3), 120, dtype=np.uint8)
    path = os.path.join(tmp, 'cn' + ext)
    cv2.imwrite(path, img)
    M.write_exif(path, cue, 'N', 'E', fmt, COPY, MAKE, MODEL, LENS)
    s = M.read_exif_summary(path)
    assert (s['make'], s['model'], s['lens'], s['copyright']) == (MAKE, MODEL, LENS, COPY_EXPECT), \
        f'{fmt} 读回不符: {(s["make"], s["model"], s["lens"], s["copyright"])}'
    print(fmt, '落盘读回 OK:', s['make'], '/', s['model'], '/', s['lens'], '/', s['copyright'])

# 3. 兼容历史 UTF-8 编码的旧图: 容错读回应仍能解出
legacy = {piexif.ImageIFD.Make: '大疆'.encode('utf-8')}
assert M._exif_text_str(legacy[piexif.ImageIFD.Make]) == '大疆', 'UTF-8 旧图解码失败'
print('兼容旧 UTF-8 图 OK')

# 4. 纯英文 ASCII 往返不受影响
data_en = M.build_exif_bytes(cue, 'N', 'E', 'DJI © 2026', 'DJI', 'Mavic 3 Pro', '24mm f/2.8')
ex_en = piexif.load(data_en)
en_make = M._exif_text_str(ex_en['0th'].get(piexif.ImageIFD.Make, b''))
en_model = M._exif_text_str(ex_en['0th'].get(piexif.ImageIFD.Model, b''))
en_lens = M._exif_text_str(ex_en['Exif'].get(piexif.ExifIFD.LensModel, b''))
assert (en_make, en_model, en_lens) == ('DJI', 'Mavic 3 Pro', '24mm f/2.8')
print('英文 ASCII 往返 OK:', en_make, '/', en_model, '/', en_lens)

print('CN EXIF ROUNDTRIP OK')
