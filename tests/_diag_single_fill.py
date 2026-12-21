# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
import theme as theme_mod
import mov_gps_exporter as m

app = QApplication([])

def build(theme_name):
    theme_mod.apply_theme(app, theme_name)
    w = m.MainWindow()
    w.resize(1280, 860)
    w.show()
    app.processEvents()
    w.set_list_view('grid')
    # 手动构造一条素材(不触发解码/缩略图线程)
    def add(path, loaded=True):
        it = m.MediaCardItem(path)
        it.setData(m.MediaCardItem.ROLE_DURATION, '00:21')
        it.setData(m.MediaCardItem.ROLE_LOADED, loaded)
        it.setData(m.MediaCardItem.ROLE_META, {'w': 3840, 'h': 2160, 'n': 1286, 'fps': 30})
        w.file_list.addItem(it)
        return it
    add(r'C:\clip\DJI_0768.MP4')
    w._render_all_cards()
    app.processEvents()
    box = w.file_list.parentWidget()
    cards = [w.grid_layout.itemAt(i).widget() for i in range(w.grid_layout.count())]
    print(f'[{theme_name}] list_box w={box.width()} cards={len(cards)}')
    for c in cards:
        cover = c.findChild(m.CoverThumb)
        print(f'  card w={c.width()} h={c.height()} cover_h={cover.height() if cover else "-"}')
    return w, cards

for th in ('light', 'dark'):
    w, cards = build(th)
    tag = 'light' if th == 'light' else 'dark'
    w.grab().save(rf'C:\Users\hu\Pictures\豆包\single_fill_{tag}.png')
    # 再加第二条, 确认恢复两列
    w.file_list.clear()
    add2 = m.MediaCardItem(r'C:\clip\DJI_0769.MP4')
    add2.setData(m.MediaCardItem.ROLE_DURATION, '00:18')
    add2.setData(m.MediaCardItem.ROLE_LOADED, False)
    add2.setData(m.MediaCardItem.ROLE_META, {'w': 1920, 'h': 1080, 'n': 540, 'fps': 30})
    w.file_list.addItem(add2)
    add3 = m.MediaCardItem(r'C:\clip\DJI_0770.MP4')
    add3.setData(m.MediaCardItem.ROLE_DURATION, '00:12')
    add3.setData(m.MediaCardItem.ROLE_LOADED, False)
    add3.setData(m.MediaCardItem.ROLE_META, {'w': 1920, 'h': 1080, 'n': 360, 'fps': 30})
    w.file_list.addItem(add3)
    w._render_all_cards()
    app.processEvents()
    cards2 = [w.grid_layout.itemAt(i).widget() for i in range(w.grid_layout.count())]
    print(f'[{th}] two-col cards={len(cards2)} widths={[c.width() for c in cards2]}')
    w.grab().save(rf'C:\Users\hu\Pictures\豆包\two_col_{tag}.png')
    w.close()

print('DONE')
