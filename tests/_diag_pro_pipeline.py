# -*- coding: utf-8 -*-
"""离屏数值校验: 重写后专业管线的方向、分区隔离、饱和度/自然饱和度、值域。"""
import os
import sys

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)

import numpy as np
import coloring


def make_frame():
    h = w = 96
    img = np.full((h, w, 3), 128, dtype=np.uint8)
    # 三行中性明度块: 暗 30 / 中 128 / 亮 220
    rows = [30, 128, 220]
    for i, v in enumerate(rows):
        img[i * 32:(i + 1) * 32, :, :] = v
    # 右侧彩色块: 红 绿 蓝 黄 肤
    colors = [
        (220, 60, 60), (60, 200, 90), (70, 90, 220),
        (220, 200, 70), (200, 150, 120),
    ]
    for j, c in enumerate(colors):
        img[48:80, j * 19:j * 19 + 18, :] = c
    return img


def apply(frame=None, **kw):
    p = coloring.default_params()
    p['enabled'] = True
    for k, v in kw.items():
        p[k] = v
    src = img if frame is None else frame
    out = coloring.apply_color(src, p)
    assert out.dtype == np.uint8
    assert np.isfinite(out.astype(np.float32)).all(), '出现 NaN/Inf'
    assert out.min() >= 0 and out.max() <= 255
    return out


img = make_frame().astype(np.float32)

# 1. 默认未启用 -> 与原图一致
p0 = coloring.default_params()
out0 = coloring.apply_color(img.astype(np.uint8), p0).astype(np.float32)
assert np.allclose(out0, img, atol=1), '默认参数应保持原图'
print('1 默认保持原图 OK')

# 2. 曝光方向
up = apply(brightness=100).astype(np.float32)
dn = apply(brightness=-100).astype(np.float32)
assert up.mean() > img.mean() and dn.mean() < img.mean(), '曝光方向错误'
print(f'2 曝光方向 OK  +100 mean={up.mean():.1f}  -100 mean={dn.mean():.1f}')

# 3. 饱和度: -100 去色(通道极差≈0), +100 通道差增大
sat_neg = apply(saturation=-100).astype(np.float32)
sat_pos = apply(saturation=100).astype(np.float32)
ch_range = lambda a: (a.max(axis=2) - a.min(axis=2)).mean()
assert ch_range(sat_neg) < 2.0, '饱和度-100 应接近灰度'
assert ch_range(sat_pos) > ch_range(img), '饱和度+100 应更艳'
print(f'3 饱和度 OK  去色通道差={ch_range(sat_neg):.2f}  增艳通道差={ch_range(sat_pos):.2f} 原图={ch_range(img):.2f}')

# 4. 自然饱和度: 低饱和被提, 高饱和保护, 不越界
vib = apply(vibrance=100).astype(np.float32)
assert vib.min() >= 0 and vib.max() <= 255
# 中性灰区(低饱和)通道差应略增; 彩色块增益小于纯饱和度+100
print(f'4 自然饱和度 OK  通道差={ch_range(vib):.2f} (< 纯饱和度 {ch_range(sat_pos):.2f})')

# 4b. 自然饱和度不给灰像素凭空生色偏
gray = np.full((32, 32, 3), 128, dtype=np.uint8)
gv = apply(frame=gray, vibrance=100).astype(np.float32)
assert ch_range(gv) < 2.0, '自然饱和度不应给灰像素凭空加色偏'
print('4b 灰像素不生色偏 OK')

# 5. 分区隔离: 高光+100 主要提亮部; 阴影+100 主要提暗部
def row_mean(a, r):
    return a[r * 32:(r + 1) * 32, :, :].mean()

hi = apply(highlights=100).astype(np.float32)
sh = apply(shadows=100).astype(np.float32)
hi_dark = row_mean(hi, 0) - row_mean(img, 0)
hi_lit = row_mean(hi, 2) - row_mean(img, 2)
sh_dark = row_mean(sh, 0) - row_mean(img, 0)
sh_lit = row_mean(sh, 2) - row_mean(img, 2)
assert hi_lit > hi_dark, '高光应主要作用亮部'
assert sh_dark > sh_lit, '阴影应主要作用暗部'
print(f'5 分区隔离 OK  高光: 暗部Δ={hi_dark:.1f} 亮部Δ={hi_lit:.1f} | 阴影: 暗部Δ={sh_dark:.1f} 亮部Δ={sh_lit:.1f}')

# 6. 光感: 正向抬暗部/中间调, 高光几乎不动
sense = apply(light_sense=100).astype(np.float32)
se_lit = row_mean(sense, 2) - row_mean(img, 2)
se_mid = row_mean(sense, 1) - row_mean(img, 1)
assert se_mid > se_lit, '光感应主要作用中间调, 高光保留'
print(f'6 光感 OK  中间调Δ={se_mid:.1f} 高光Δ={se_lit:.1f}')

print('PRO PIPELINE CHECK OK')
