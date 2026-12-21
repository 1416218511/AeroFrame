# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
import mov_gps_exporter as m

app = QApplication([])

OUT_DIR = r'C:\Users\hu\Desktop'
TRACK = r'Z:\clip\DJI_0749.kml'

# 场景 C: 设置落盘
w1 = m.MainWindow()
w1.out_dir_edit.setText(OUT_DIR)
w1.track_path_edit.setText(TRACK)
w1._track_path_custom = True
w1._save_settings()
saved_track = w1.settings.value('track_path', '')
saved_custom = w1.settings.value('track_path_custom', False, type=bool)

# 场景 A: 重新构造窗口, 从设置回填
w2 = m.MainWindow()
app.processEvents()

checks = [
    ('落盘: track_path 已保存', saved_track == TRACK),
    ('落盘: track_path_custom 已保存', saved_custom is True),
    ('回填: out_dir 记住上次值', w2.out_dir_edit.text() == OUT_DIR),
    ('回填: track_path 记住完整路径', w2.track_path_edit.text() == TRACK),
    ('回填: 手动标记被读回', w2._track_path_custom is True),
]

# 场景 B: 清空列表保留导出路径(仅清视频/SRT)
w2.video_path = r'Z:\clip\DJI_0749.MP4'
w2.srt_path = r'Z:\clip\DJI_0749.srt'
w2.mov_edit.setText(w2.video_path)
w2.srt_edit.setText(w2.srt_path)
w2.clear_files()
app.processEvents()

checks += [
    ('清空后: out_dir 保留', w2.out_dir_edit.text() == OUT_DIR),
    ('清空后: track_path 保留', w2.track_path_edit.text() == TRACK),
    ('清空后: 手动标记保留', w2._track_path_custom is True),
    ('清空后: mov_edit 已清空', w2.mov_edit.text() == ''),
    ('清空后: srt_edit 已清空', w2.srt_edit.text() == ''),
    ('清空后: 列表已清空', w2.file_list.count() == 0),
]

# 清理离屏测试写入的键, 避免污染真实配置
w2.settings.remove('out_dir')
w2.settings.remove('track_path')
w2.settings.remove('track_path_custom')

ok = True
for name, passed in checks:
    print(('PASS' if passed else 'FAIL'), name)
    ok = ok and passed

w2.close()
w1.close()
app.quit()
print('ALL PASS' if ok else 'HAS FAIL')
