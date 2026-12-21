# -*- coding: utf-8 -*-
import os, sys
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)

from mov_gps_exporter import create_app

app, w = create_app()
w.chk_no_exif.setChecked(True)
w.chk_no_gps.setChecked(True)
w.chk_supplement.setChecked(True)
app.processEvents()

out = r'C:\Users\hu\Pictures\豆包\supplement_row_preview.png'
w.grab().save(out)
print('saved', out)
