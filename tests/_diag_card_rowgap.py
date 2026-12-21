# -*- coding: utf-8 -*-
import os, sys
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import QApplication, QLabel
import theme as theme_mod
import mov_gps_exporter as m

app = QApplication([])
theme_mod.apply_theme(app, 'dark')
w = m.MainWindow()
w.resize(1280, 860)
w.show()
app.processEvents()
w.set_list_view('grid')

def add(idx, loaded=False):
    it = m.MediaCardItem(rf'C:\clip\DJI_{760+idx:04d}.MP4')
    it.setData(m.MediaCardItem.ROLE_DURATION, '00:19')
    it.setData(m.MediaCardItem.ROLE_LOADED, loaded)
    it.setData(m.MediaCardItem.ROLE_META, {'w': 3840, 'h': 2160, 'n': 1163, 'fps': 30})
    w.file_list.addItem(it)
    return it

def report(n, tag):
    w._render_all_cards()
    app.processEvents()
    cards = [w.grid_layout.itemAt(i).widget() for i in range(w.grid_layout.count())]
    print(f'--- {tag}: {n} 条, 卡片数={len(cards)} ---')
    for ci, c in enumerate(cards):
        cover = c.findChild(m.CoverThumb)
        labels = c.findChildren(QLabel)
        ys = [(l.y(), l.height()) for l in labels]
        print(f'  card{ci} h={c.height()} cover_h={cover.height()} labels(y,h)={ys}')
    w.grab().save(rf'C:\Users\hu\Pictures\豆包\card_rowgap_{tag}.png')

for n, tag in [(2, 'two'), (6, 'many')]:
    w.file_list.clear()
    for i in range(n):
        add(i, loaded=(i == 0))
    report(n, tag)

w.close()
app.quit()
print('DONE')
