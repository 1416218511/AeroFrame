# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QPixmap
import theme as theme_mod
import mov_gps_exporter as m

app = QApplication([])
theme_mod.apply_theme(app, 'dark')
w = m.MainWindow()
w.resize(1280, 860)
w.show()
app.processEvents()

# 模拟“已加载一个素材”的状态(离屏不真解码)
w.video_path = r'Z:\clip\DJI_0749.MP4'
w.srt_path = r'Z:\clip\DJI_0749.srt'
w.mov_edit.setText(w.video_path)
w.srt_edit.setText(w.srt_path)
w.out_dir_edit.setText(r'C:\Users\hu\Desktop')
w.track_path_edit.setText(r'Z:\clip\DJI_0749.kml')
w.frame_index = 5
w.frame_count = 3167
w.last_pixmap = QPixmap(64, 36)
w.last_pixmap_src = QPixmap(64, 36)
w._track_path_custom = True

w.clear_files()
app.processEvents()

checks = [
    ('video_path 已释放', w.video_path == ''),
    ('srt_path 已释放', w.srt_path == ''),
    ('mov_edit 已清空', w.mov_edit.text() == ''),
    ('srt_edit 已清空', w.srt_edit.text() == ''),
    ('out_dir_edit 保留', w.out_dir_edit.text() == r'C:\Users\hu\Desktop'),
    ('track_path_edit 保留', w.track_path_edit.text() == r'Z:\clip\DJI_0749.kml'),
    ('decoder 已释放', w.decoder is None),
    ('预览帧缓存已清', w.last_pixmap is None and w.last_pixmap_src is None),
    ('预览回到 idle 文字', w.video_label.text() == m.T('video_idle')),
    ('滑块复位 0', w.slider.maximum() == 0 and w.slider.minimum() == 0),
    ('帧索引复位 -1', w.frame_index == -1),
    ('列表已清空', w.file_list.count() == 0),
]
ok = True
for name, passed in checks:
    print(('PASS' if passed else 'FAIL'), name)
    ok = ok and passed

w.grab().save(r'C:\Users\hu\Pictures\豆包\clear_release_after.png')
w.close()
app.quit()
print('ALL PASS' if ok else 'HAS FAIL')
