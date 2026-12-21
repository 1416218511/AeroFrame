# -*- coding: utf-8 -*-
import os, sys, tempfile
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
import cv2
import numpy as np
import mov_gps_exporter as M

cue = M.Cue(
    start=0, end=1000, body='lat: 30.100 lon: 90.200',
    lat=30.1, lon=90.2,
    shoot_dt='2026:12:21 12:00:00', subsec='123',
    exposure_time=(1, 1000), fnumber=2.8, iso=100, altitude=4500.0,
)

tmp = tempfile.mkdtemp()
for fmt, ext in (('jpg', '.jpg'), ('png', '.png')):
    img = np.full((64, 64, 3), 120, dtype=np.uint8)
    path = os.path.join(tmp, 'out' + ext)
    cv2.imwrite(path, img)
    M.write_exif(path, cue, 'N', 'E', fmt, '测试版权')
    print(fmt, 'EXIF 写入 OK, size=', os.path.getsize(path))

# 无拍摄时间/无 GPS 的兜底场景
cue2 = M.Cue(start=0, end=1000, body='x', lat=None, lon=None)
data = M.build_exif_bytes(cue2, 'N', 'E', '')
print('空元数据 dump OK, bytes=', len(data))
print('EXIF EXPORT CHECK OK')
