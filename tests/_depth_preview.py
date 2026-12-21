# -*- coding: utf-8 -*-
"""临时: 在改色三角基础上加悬浮/立体感候选, 造型不动。全程 float 合成防溢出。"""
import cv2, numpy as np
src = r'C:\Users\hu\Pictures\豆包\三角叠层_软件色系_改色.png'
out = r'C:\Users\hu\Pictures\豆包\三角叠层_立体候选.png'

raw = np.fromfile(src, dtype=np.uint8)
img = cv2.imdecode(raw, cv2.IMREAD_UNCHANGED)
h0, w0 = img.shape[:2]
scale = 140.0 / h0
nw, nh = int(w0 * scale), 140
img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA).astype(np.float32)
bgr = img[:, :, :3]
a = img[:, :, 3] / 255.0

DEEP = np.array([102.0, 78.0, 14.0])  # BGR 深青 #0E4E66
CARD = np.array([238.0, 240.0, 242.0])

def shift(mask, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(mask, M, (mask.shape[1], mask.shape[0]), flags=cv2.INTER_NEAREST)

def over(base, rgb, mask):
    m = mask[:, :, None]
    return base * (1 - m) + rgb * m

def shadow(off, blur, alpha):
    sh = cv2.GaussianBlur(shift(a, *off), (0, 0), blur)
    sh = sh / 255.0 * alpha
    return over(np.tile(CARD, (nh, nw, 1)), DEEP, sh)

# A 柔和投影悬浮
def variant_a():
    base = shadow((10, 16), 10, 0.35)
    return over(base, bgr, a)

# B 球面高光
def variant_b():
    base = over(np.tile(CARD, (nh, nw, 1)), bgr, a)
    hl = np.zeros((nh, nw), np.float32)
    cv2.ellipse(hl, (nw // 2, int(nh * 0.22)), (int(nw * 0.32), int(nh * 0.26)), 0, 0, 360, 1, -1)
    hl = cv2.GaussianBlur(hl, (0, 0), 12) * a * 0.28
    return over(base, np.full_like(bgr, 255.0), hl)

# C 侧边厚度
def variant_c():
    deep = shift(a, 12, 12)
    base = over(np.tile(CARD, (nh, nw, 1)), DEEP, deep)
    return over(base, bgr, a)

# D 投影 + 厚度 + 高光
def variant_d():
    base = shadow((10, 16), 10, 0.30)
    base = over(base, DEEP, shift(a, 8, 8) / 255.0)
    base = over(base, bgr, a)
    hl = np.zeros((nh, nw), np.float32)
    cv2.ellipse(hl, (nw // 2, int(nh * 0.22)), (int(nw * 0.3), int(nh * 0.24)), 0, 0, 360, 1, -1)
    hl = cv2.GaussianBlur(hl, (0, 0), 12) * a * 0.22
    return over(base, np.full_like(bgr, 255.0), hl)

V = [('A', variant_a), ('B', variant_b), ('C', variant_c), ('D', variant_d)]
CELL = 210
PAD = 25
W = CELL * 4
H = CELL + 30
canvas = np.full((H, W, 3), CARD, np.uint8)
for i, (name, fn) in enumerate(V):
    tile = np.clip(fn(), 0, 255).astype(np.uint8)
    th, tw = tile.shape[:2]
    ox = i * CELL + (CELL - tw) // 2
    canvas[PAD:PAD + th, ox:ox + tw] = tile
    cv2.putText(canvas, name, (i * CELL + CELL // 2 - 6, H - 8),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (19, 104, 138), 1)

ok, buf = cv2.imencode('.png', canvas)
with open(out, 'wb') as f:
    f.write(buf.tobytes())
print('SAVED', out)
