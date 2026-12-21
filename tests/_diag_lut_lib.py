# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QSettings
app = QApplication([])
s = QSettings('WorkBuddy', 'DJI MOV-TO-PIC EXPORT')
raw = s.value('color_lut_library', '')
print('raw repr:', repr(raw))
import json
try:
    lib = json.loads(raw) if raw else []
except Exception as e:
    lib = []
    print('parse err', e)
for p in lib:
    print('exists=', os.path.isfile(p), '|', p)
