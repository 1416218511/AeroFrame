# -*- coding: utf-8 -*-
"""离屏打包最新源码 zip: 排除备份/缓存/构建产物/tests 样例输出。"""
import os
import zipfile
import datetime

ROOT = r"C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI"
EXCLUDE_DIRS = {"__pycache__", "build", "build_dir", "dist", "installer_output", "tests"}
EXCLUDE_PREFIX = "_backup_before_"
EXCLUDE_EXT = {".pyc", ".pyo"}

today = datetime.date.today().strftime("%Y%m%d")
out = os.path.join(ROOT, f"AeroFrame航帧_源码_{today}.zip")

count = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if not (
            d in EXCLUDE_DIRS or d.startswith(EXCLUDE_PREFIX)
        )]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext in EXCLUDE_EXT:
                continue
            if fn == os.path.basename(out):
                continue
            full = os.path.join(dirpath, fn)
            arc = os.path.relpath(full, ROOT)
            zf.write(full, arc)
            count += 1

print("ZIP:", out)
print("FILES:", count)
print("SIZE_MB:", round(os.path.getsize(out) / 1024 / 1024, 2))
