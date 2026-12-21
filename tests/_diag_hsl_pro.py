# -*- coding: utf-8 -*-
"""离屏校验: HSL 八色专业算法 — 色相旋转/饱和增益/明度提亮/灰像素不染色/值域。"""
import os
import sys

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
ROOT = r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI'
sys.path.insert(0, ROOT)

import numpy as np
import coloring


def frame():
    img = np.full((64, 64, 3), 128, dtype=np.uint8)
    # 行: 红 / 绿 / 蓝 / 黄 / 灰 (BGR 顺序)
    rows = [(60, 60, 220), (90, 200, 60), (220, 90, 70), (70, 200, 220), (128, 128, 128)]
    for i, c in enumerate(rows):
        img[i * 12:(i + 1) * 12, :, :] = c
    return img


def run(**kw):
    p = coloring.default_params()
    p['enabled'] = True
    for c, vals in kw.items():
        p['hsl'][c] = vals
    out = coloring.apply_color(frame(), p)
    assert out.dtype == np.uint8
    assert np.isfinite(out.astype(np.float32)).all(), '出现 NaN/Inf'
    assert out.min() >= 0 and out.max() <= 255
    return out.astype(np.float32)


def row_hue(a, r):
    px = a[r * 12:(r + 1) * 12, :, :] / 255.0
    h, _, _ = coloring._rgb_to_hsl(px[..., ::-1])
    return np.median(h)


def sat_range(a, r):
    px = a[r * 12:(r + 1) * 12, :, :]
    return (px.max(axis=2) - px.min(axis=2)).mean()


# 1. 默认 -> 原图一致
p0 = coloring.default_params()
o0 = coloring.apply_color(frame(), p0).astype(np.float32)
assert np.allclose(o0, frame().astype(np.float32), atol=1), '默认应保持原图'
print('1 默认保持原图 OK')

# 2. 红色相 +100: 红(0°)向 120°(绿) 旋转
o = run(red={'h': 100, 's': 0, 'l': 0})
rh = row_hue(o, 0)
assert 90 < rh < 150, f'红色相应转约 120°, 实测 {rh:.1f}'
print(f'2 红色相 +100 -> 色相 {rh:.1f}°(≈120°) OK')

# 3. 红饱和: +100 增艳, -100 去色
o_sat = run(red={'h': 0, 's': 100, 'l': 0})
o_des = run(red={'h': 0, 's': -100, 'l': 0})
base = sat_range(frame().astype(np.float32), 0)
assert sat_range(o_sat, 0) > base, '饱和+100 应更艳'
assert sat_range(o_des, 0) < 3.0, '饱和-100 应接近灰度'
print(f'3 红饱和 OK  增艳={sat_range(o_sat,0):.1f} 去色={sat_range(o_des,0):.1f} 原图={base:.1f}')

# 4. 红明度 +100: 红色块变亮, 色相/饱和基本保持
o_lum = run(red={'h': 0, 's': 0, 'l': 100})
assert o_lum[0:12].mean() > frame().astype(np.float32)[0:12].mean(), '明度+100 应变亮'
assert abs(row_hue(o_lum, 0) - 0) < 25, '明度调整不应明显改变色相'
print(f'4 红明度 +100 -> 均值 {o_lum[0:12].mean():.1f} 色相 {row_hue(o_lum,0):.1f}° OK')

# 5. 灰像素不被 HSL 染色
o_gray = run(red={'h': 100, 's': 100, 'l': 100})
gray_range = sat_range(o_gray, 4)
assert gray_range < 3.0, '灰像素不应被色相/饱和染色'
print(f'5 灰像素不染色 OK 通道差={gray_range:.2f}')

# 6. 只影响目标色: 调红色相, 绿/蓝色块色相基本不动
gh = row_hue(o, 1); bh = row_hue(o, 2)
assert abs(gh - 120) < 30 and abs(bh - 240) < 30, '非目标色不应被明显带动'
print(f'6 目标隔离 OK 绿 {gh:.1f}° 蓝 {bh:.1f}°')

print('HSL PRO CHECK OK')
