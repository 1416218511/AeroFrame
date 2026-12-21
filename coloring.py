# -*- coding: utf-8 -*-
"""画面调色管线 (8-bit BGR uint8 内部处理)。

设计原则:
- 纯函数模块, 不依赖 Qt, 便于预览与导出复用同一套调整逻辑;
- 输入/输出均为 OpenCV BGR uint8 (H×W×3);
- 参数以可序列化 dict 保存, 方便 QSettings 记忆;
- 分四个页签: 基础 / HSL / 曲线 / 色轮, 另含 LUT 与效果类参数。

参数范围:
  色彩/明度滑块 -100 ~ 100; 锐化/颗粒 0 ~ 100; LUT 强度 0 ~ 100。
"""
import os
import numpy as np

# ---------------- 元数据 ----------------

CURVE_CHANNELS = ('luma', 'r', 'g', 'b')

# HSL 八个目标色 (键名 -> 中心色相, 度)
HSL_COLORS = ('red', 'orange', 'yellow', 'green',
              'cyan', 'blue', 'purple', 'magenta')
HSL_HUE = {
    'red': 0.0, 'orange': 30.0, 'yellow': 60.0, 'green': 120.0,
    'cyan': 180.0, 'blue': 240.0, 'purple': 280.0, 'magenta': 320.0,
}

# 滑块分组 (供 UI 排布)
SLIDER_SPECS = {
    'color': [
        ('temp', '色温', -100, 100, 0),
        ('tint', '色调', -100, 100, 0),
        ('saturation', '饱和度', -100, 100, 0),
        ('vibrance', '自然饱和度', -100, 100, 0),
    ],
    'light': [
        ('brightness', '亮度', -100, 100, 0),
        ('contrast', '对比度', -100, 100, 0),
        ('highlights', '高光', -100, 100, 0),
        ('shadows', '阴影', -100, 100, 0),
        ('whites', '白色', -100, 100, 0),
        ('blacks', '黑色', -100, 100, 0),
        ('light_sense', '光感', -100, 100, 0),
    ],
    'effect': [
        ('vignette', '暗角', -100, 100, 0),
    ],
}

SCALE_KEYS = ('temp', 'tint', 'saturation', 'vibrance', 'brightness',
              'contrast', 'highlights', 'shadows', 'whites', 'blacks',
              'light_sense', 'vignette')


def _default_hsl():
    return {c: {'h': 0, 's': 0, 'l': 0} for c in HSL_COLORS}


def default_params():
    """返回一份默认 (未调色) 参数 dict。"""
    return {
        'enabled': False,
        'lut_enabled': True,
        'lut_path': '',
        'lut_strength': 100,
        'skin_protect': 0,
        'temp': 0, 'tint': 0, 'saturation': 0, 'vibrance': 0,
        'brightness': 0, 'contrast': 0, 'highlights': 0, 'shadows': 0,
        'whites': 0, 'blacks': 0, 'light_sense': 0,
        'sharpen': 0, 'grain': 0, 'fade': 0, 'vignette': 0,
        'hsl': _default_hsl(),
        'curves': {ch: [[0, 0], [255, 255]] for ch in CURVE_CHANNELS},
    }


def _clip_int(v, lo, hi, dflt=0):
    try:
        return int(np.clip(float(v), lo, hi))
    except (TypeError, ValueError):
        return dflt


def normalize_params(raw):
    """把外部 (QSettings 读取/旧版本) 参数规整为合法默认结构。"""
    p = default_params()
    if not isinstance(raw, dict):
        return p
    p['enabled'] = bool(raw.get('enabled', False))
    p['lut_enabled'] = bool(raw.get('lut_enabled', True))
    if isinstance(raw.get('lut_path'), str):
        p['lut_path'] = raw['lut_path']
    p['lut_strength'] = _clip_int(raw.get('lut_strength', 100), 0, 100, 100)
    p['skin_protect'] = _clip_int(raw.get('skin_protect', 0), 0, 100, 0)

    for grp in ('color', 'light', 'effect'):
        for key, _label, lo, hi, dflt in SLIDER_SPECS[grp]:
            p[key] = _clip_int(raw.get(key, dflt), lo, hi, dflt)

    # HSL
    hsl = raw.get('hsl', {})
    if isinstance(hsl, dict):
        for c in HSL_COLORS:
            src = hsl.get(c, {})
            if isinstance(src, dict):
                p['hsl'][c] = {
                    'h': _clip_int(src.get('h', 0), -100, 100),
                    's': _clip_int(src.get('s', 0), -100, 100),
                    'l': _clip_int(src.get('l', 0), -100, 100),
                }
    # 曲线
    cur = raw.get('curves', {})
    if isinstance(cur, dict):
        for ch in CURVE_CHANNELS:
            pts = cur.get(ch)
            if isinstance(pts, list) and len(pts) >= 2:
                p['curves'][ch] = _sanitize_points(pts)
    return p


def _sanitize_points(pts):
    """清洗曲线控制点: 限幅 0~255, 按 x 排序, 过滤非法点。"""
    clean = []
    for pt in pts:
        try:
            x, y = float(pt[0]), float(pt[1])
        except (TypeError, ValueError, IndexError):
            continue
        x = float(np.clip(x, 0, 255))
        y = float(np.clip(y, 0, 255))
        clean.append([x, y])
    if len(clean) < 2:
        clean = [[0, 0], [255, 255]]
    clean.sort(key=lambda q: q[0])
    return clean


def _curve_lut(points):
    """控制点 -> 256 级查找表 (0~255)。

    控制点间用 Catmull-Rom 平滑样条连接(对标 LR/PS/剪映的平滑曲线),
    端点固定; 仅两个点时退化为线性直线。
    """
    pts = _sanitize_points(points)
    xs = np.array([q[0] for q in pts], dtype=np.float32)
    ys = np.array([q[1] for q in pts], dtype=np.float32)
    idx = np.arange(256, dtype=np.float32)

    if len(xs) <= 2:
        lut = np.interp(idx, xs, ys)
        return np.clip(lut, 0, 255)

    lut = np.interp(idx, xs, ys)  # 兜底基线
    n = len(xs)
    for i in range(n - 1):
        x1, y1 = xs[i], ys[i]
        x2, y2 = xs[i + 1], ys[i + 1]
        if x2 - x1 <= 1e-3:
            continue
        y0 = ys[max(i - 1, 0)]
        y3 = ys[min(i + 2, n - 1)]
        mask = (idx >= x1) & (idx <= x2)
        t = (idx[mask] - x1) / (x2 - x1)
        t2 = t * t
        t3 = t2 * t
        y = 0.5 * ((2.0 * y1)
                   + (-y0 + y2) * t
                   + (2.0 * y0 - 5.0 * y1 + 4.0 * y2 - y3) * t2
                   + (-y0 + 3.0 * y1 - 3.0 * y2 + y3) * t3)
        lut[mask] = y
    return np.clip(lut, 0, 255)


# ---------------- .cube LUT 解析 ----------------

def load_cube_lut(path):
    """解析 .cube 3D LUT, 返回 (size, ndarray[N,N,N,3] 顺序 rgb, 0~255)。失败返回 None。"""
    if not path or not os.path.isfile(path):
        return None
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
    except OSError:
        return None

    size = None
    rows = []
    for line in lines:
        s = line.strip()
        if not s or s.startswith('#'):
            continue
        up = s.upper()
        if up.startswith('LUT_3D_SIZE'):
            try:
                size = int(s.split()[1])
            except (IndexError, ValueError):
                pass
            continue
        if up.startswith('TITLE') or up.startswith('DOMAIN_'):
            continue
        parts = s.replace(',', ' ').split()
        if len(parts) == 3:
            try:
                rows.append([float(parts[0]), float(parts[1]), float(parts[2])])
            except ValueError:
                continue
    if size is None or size < 2 or len(rows) < size ** 3:
        return None
    rows = rows[:size ** 3]
    arr = np.array(rows, dtype=np.float32) * 255.0
    arr = arr.reshape(size, size, size, 3)
    return size, arr


def _apply_cube(bgr, lut, nearest=False):
    """对 BGR 帧应用 3D LUT。

    nearest=True 时用最近邻采样(快约 10 倍, 仅用于低分辨率预览);
    默认 False 走三线性插值(成片全画质)。
    """
    if lut is None:
        return bgr
    size, arr = lut
    h, w, _ = bgr.shape
    rgb = bgr[:, :, ::-1].astype(np.float32) / 255.0
    r = rgb[:, :, 0] * (size - 1)
    g = rgb[:, :, 1] * (size - 1)
    b = rgb[:, :, 2] * (size - 1)

    def _clamp(v):
        return np.clip(v, 0, size - 1.001)

    r, g, b = _clamp(r), _clamp(g), _clamp(b)

    if nearest:
        r0 = np.floor(r).astype(np.int32)
        g0 = np.floor(g).astype(np.int32)
        b0 = np.floor(b).astype(np.int32)
        out = arr[b0, g0, r0, :]
        out = np.clip(out, 0, 255)
        return out[:, :, ::-1].astype(np.float32)

    r0 = np.floor(r).astype(np.int32); r1 = r0 + 1
    g0 = np.floor(g).astype(np.int32); g1 = g0 + 1
    b0 = np.floor(b).astype(np.int32); b1 = b0 + 1
    fr = (r - r0)[..., None]
    fg = (g - g0)[..., None]
    fb = (b - b0)[..., None]

    def _sample(bb, gg, rr):
        return arr[bb, gg, rr, :]

    c000 = _sample(b0, g0, r0)
    c100 = _sample(b0, g0, r1)
    c010 = _sample(b0, g1, r0)
    c110 = _sample(b0, g1, r1)
    c001 = _sample(b1, g0, r0)
    c101 = _sample(b1, g0, r1)
    c011 = _sample(b1, g1, r0)
    c111 = _sample(b1, g1, r1)

    c00 = c000 * (1 - fr) + c100 * fr
    c10 = c010 * (1 - fr) + c110 * fr
    c01 = c001 * (1 - fr) + c101 * fr
    c11 = c011 * (1 - fr) + c111 * fr
    c0 = c00 * (1 - fg) + c10 * fg
    c1 = c01 * (1 - fg) + c11 * fg
    out = c0 * (1 - fb) + c1 * fb
    out = np.clip(out, 0, 255)
    return out[:, :, ::-1].astype(np.float32)


# ---------------- 色彩空间辅助 ----------------

def _rgb_to_hsl(rgb):
    """rgb: H×W×3 0~1 -> (h∈0~360, s∈0~1, l∈0~1)。"""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = rgb.max(-1)
    mn = rgb.min(-1)
    df = mx - mn
    df_safe = np.where(df > 1e-6, df, 1.0)
    rc = np.where(df > 1e-6, (mx - r) / df_safe, 0.0)
    gc = np.where(df > 1e-6, (mx - g) / df_safe, 0.0)
    bc = np.where(df > 1e-6, (mx - b) / df_safe, 0.0)
    h = np.where(mx == r, bc - gc,
                 np.where(mx == g, 2 + rc - bc, 4 + gc - rc)) * 60.0
    h = h % 360.0
    l = (mx + mn) / 2.0
    s = np.where(df > 1e-6,
                  np.where(l < 0.5, df / (mx + mn + 1e-6),
                           df / (2 - mx - mn + 1e-6)), 0.0)
    return h, s, l


def _hsl_to_rgb(h, s, l):
    """h∈0~360, s/l∈0~1 -> rgb 0~1 H×W×3。"""
    h = (h % 360.0) / 360.0
    q = np.where(l < 0.5, l * (1 + s), l + s - l * s)
    p = 2 * l - q

    def _t2c(t):
        t = t % 1.0
        out = np.zeros_like(t)
        m1 = t < 1 / 6
        m2 = (t >= 1 / 6) & (t < 1 / 2)
        m3 = (t >= 1 / 2) & (t < 2 / 3)
        m4 = t >= 2 / 3
        out[m1] = p[m1] + (q[m1] - p[m1]) * 6 * t[m1]
        out[m2] = q[m2]
        out[m3] = p[m3] + (q[m3] - p[m3]) * (2 / 3 - t[m3]) * 6
        out[m4] = p[m4]
        return out

    r = _t2c(h + 1 / 3)
    g = _t2c(h)
    b = _t2c(h - 1 / 3)
    return np.stack([r, g, b], axis=-1)


# ---------------- 主处理 ----------------

def _luma(bgr):
    b = bgr[:, :, 0]; g = bgr[:, :, 1]; r = bgr[:, :, 2]
    return 0.114 * b + 0.587 * g + 0.299 * r


def _smoothstep(e0, e1, x):
    """Hermite 平滑阶跃: x≤e0→0, x≥e1→1, 中间平滑过渡(软肩)。"""
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _apply_hsl(img, p):
    """在 HSL 空间按八色目标调整色相/饱和度/明度; img 0~255 BGR。

    顺序: 先转色相(Hue) -> 再调饱和度(Saturation) -> 后调明度(Luminance),
    与 Lightroom / 剪映 HSL 一致; 八色色带羽化重叠, 低饱和像素不参与转色。
    """
    # 全默认时直接返回原图
    if all(p['hsl'][c]['h'] == 0 and p['hsl'][c]['s'] == 0 and p['hsl'][c]['l'] == 0
           for c in HSL_COLORS):
        return img

    rgb = img[:, :, ::-1].astype(np.float32) / 255.0
    h, s, l = _rgb_to_hsl(rgb)

    centers = np.array([HSL_HUE[c] for c in HSL_COLORS], dtype=np.float32)
    dh = np.array([p['hsl'][c]['h'] for c in HSL_COLORS], dtype=np.float32)
    ds = np.array([p['hsl'][c]['s'] for c in HSL_COLORS], dtype=np.float32)
    dl = np.array([p['hsl'][c]['l'] for c in HSL_COLORS], dtype=np.float32)

    # 八色环形距离 + 钟形羽化权重(半宽 28°), 相邻色平滑过渡无硬边
    hue = h[..., None]
    dist = np.abs(((hue - centers) + 180.0) % 360.0 - 180.0)
    w = np.clip(1.0 - dist / 28.0, 0.0, 1.0)
    # 低饱和门控: 近灰像素无色彩归属, 不参与色相/饱和度调整
    sat_gate = np.clip(s * 2.0, 0.0, 1.0)[..., None]
    w = w * sat_gate
    # 权重归一化, 防止相邻色重叠区叠加过冲
    wsum = w.sum(axis=2, keepdims=True)
    wsum_safe = np.where(wsum > 1e-6, wsum, 1.0)
    wn = np.where(wsum > 1e-6, w / wsum_safe, 0.0)

    # 1) 色相: 滑块 ±100 -> ±120°, 沿色环连续旋转, 相位回绕 360°
    h = (h + (wn * (dh / 100.0 * 120.0)).sum(axis=2)) % 360.0

    # 2) 饱和度: 围绕当前 S 乘性增益; 负向拉向 0 去色, 未归属像素保持不变
    g = 1.0 + (ds / 100.0) * 1.2
    sat_factor = (wn * g).sum(axis=2) + (1.0 - wsum[..., 0])
    s = np.clip(s * sat_factor, 0.0, 1.0)

    # 3) 明度: 只调明暗, 不动色相与饱和度; 幅度克制, 避免纯色被推到白/黑而丢色
    l = np.clip(l + (wn * (dl / 100.0) * 0.32).sum(axis=2), 0.0, 1.0)

    out = _hsl_to_rgb(h, s, l)
    return out[:, :, ::-1] * 255.0


def _apply_effects(img, p):
    """效果类: 暗角。img 0~255 BGR float。"""
    h, w, _ = img.shape

    # 暗角: 径向 mask, >0 压暗四周, <0 提亮
    if p['vignette'] != 0:
        vy, vx = np.mgrid[0:h, 0:w]
        cy, cx = h / 2.0, w / 2.0
        dist = np.sqrt(((vy - cy) / cy) ** 2 + ((vx - cx) / cx) ** 2)
        mask = np.clip(dist - 0.6, 0, 1)
        v = p['vignette'] / 100.0 * 60.0
        img = img - mask[..., None] * v

    return img


def apply_color(bgr, params, lut_cache=None, lut_nearest=False):
    """对 BGR uint8 帧套用调色参数, 返回新的 BGR uint8 帧。

    lut_cache: 可选 dict 缓存 {path: lut}, 避免每帧重复解析 .cube。
    未启用 / 参数全默认时返回原图拷贝。
    """
    if bgr is None:
        return None
    p = normalize_params(params)
    # 调整组未启用且未选 LUT 时直接返回原图; LUT 独立于调整总开关生效
    lut_on = bool(p['lut_path'] and p['lut_enabled'])
    if not p['enabled'] and not lut_on:
        return bgr.copy()

    img = bgr.astype(np.float32)

    # ---- 白平衡: 色温 / 色调 (通道增益模型) ----
    t = p['temp'] / 100.0          # -1 ~ 1
    ti = p['tint'] / 100.0
    # 色温: 暖=R↑ B↓(橙黄), 冷=R↓ B↑(蓝), G 保持
    img[:, :, 2] *= (1.0 + t * 0.35)
    img[:, :, 0] *= (1.0 - t * 0.35)
    # 色调: 品红=R↑ B↑, 绿=G↑
    img[:, :, 2] *= (1.0 + ti * 0.25)
    img[:, :, 0] *= (1.0 + ti * 0.25)
    img[:, :, 1] *= (1.0 - ti * 0.25)

    # ---- 曝光 (亮度, ±1.5 EV) ----
    ev = p['brightness'] / 100.0 * 1.5
    img = img * (2.0 ** ev)

    # ---- 对比度: 围绕中灰 0.5 的 S 曲线, 主作用中间调 ----
    l = _luma(img)
    ln = l / 255.0
    cf = max(1.0 + p['contrast'] / 100.0 * 1.5, 0.2)
    ln_c = 0.5 + (ln - 0.5) * cf
    ratio = ln_c / np.maximum(ln, 1e-3)
    img = img * ratio[:, :, None]

    # ---- 高光 / 阴影 / 白色 / 黑色 (明度分区平滑遮罩, 互不串扰) ----
    w_sh = 1.0 - _smoothstep(0.0, 0.45, ln)     # 暗部
    w_hi = _smoothstep(0.55, 1.0, ln)            # 亮部
    w_wh = _smoothstep(0.80, 1.0, ln)           # 最亮端(白点)
    w_bl = 1.0 - _smoothstep(0.0, 0.20, ln)     # 最暗端(黑场)
    delta = (w_sh * (p['shadows'] / 100.0) * 0.45
             + w_hi * (p['highlights'] / 100.0) * 0.45
             + w_wh * (p['whites'] / 100.0) * 0.40
             + w_bl * (p['blacks'] / 100.0) * 0.40)
    img = img + delta[:, :, None] * 255.0

    # ---- 光感: 剪映式通透提亮, 只抬暗部/中间调, 高光保留 ----
    w_sense = 1.0 - _smoothstep(0.60, 0.90, ln)
    img = img + (p['light_sense'] / 100.0 * 0.45 * w_sense)[:, :, None] * 255.0

    # ---- 自然饱和度(Vibrance) 先, 饱和度(Saturation) 后, 围绕 luma 拉离 ----
    luma2 = _luma(img)
    mx = img.max(axis=2)
    mn = img.min(axis=2)
    color_sat = (mx - mn) / 255.0                 # 0~1 当前饱和度
    R, G, B = img[:, :, 2], img[:, :, 1], img[:, :, 0]
    # 肤色遮罩: R≥G≥B 且 R-B 适中、明度中等, 提色时打折保护
    skin = ((R >= G) & (G >= B)).astype(np.float32)
    skin *= np.clip((R - B - 15.0) / 40.0, 0.0, 1.0)
    skin *= _smoothstep(0.35, 0.45, ln) * (1.0 - _smoothstep(0.72, 0.82, ln))
    # 自然饱和度: 低饱和多给、高饱和保护, 肤色增益压到约 35%
    v = p['vibrance'] / 100.0
    str_v = v * (1.0 - skin * 0.65)
    for ch in range(3):
        c = np.clip(1.0 + str_v * (1.2 * (1.0 - color_sat)), 0.2, None)
        img[:, :, ch] = luma2 + (img[:, :, ch] - luma2) * c
    # 饱和度: 围绕 luma 等比乘法, -1 去色, +1 翻倍
    k = 1.0 + p['saturation'] / 100.0
    img = luma2[..., None] + (img - luma2[..., None]) * k

    # ---- HSL ----
    img = _apply_hsl(img, p)

    # ---- 曲线 ----
    luma_lut = _curve_lut(p['curves']['luma'])
    if not np.allclose(luma_lut, np.arange(256), atol=0.5):
        l_new = luma_lut[np.clip(l.astype(np.int32), 0, 255)]
        ratio = l_new / np.maximum(l, 1.0)
        img = img * ratio[:, :, None]
    for ch, ch_name in ((0, 'b'), (1, 'g'), (2, 'r')):
        lut = _curve_lut(p['curves'][ch_name])
        if not np.allclose(lut, np.arange(256), atol=0.5):
            img[:, :, ch] = lut[np.clip(img[:, :, ch].astype(np.int32), 0, 255)]

    img = np.clip(img, 0, 255)

    # ---- LUT + 浓度混合 ----
    if p['lut_path'] and p['lut_enabled']:
        lut = None
        if lut_cache is not None and p['lut_path'] in lut_cache:
            lut = lut_cache[p['lut_path']]
        else:
            lut = load_cube_lut(p['lut_path'])
            if lut_cache is not None:
                lut_cache[p['lut_path']] = lut
        if lut is not None:
            lut_img = _apply_cube(img, lut, nearest=lut_nearest)
            strength = p['lut_strength'] / 100.0
            img = img * (1 - strength) + lut_img * strength

    # ---- 效果类 ----
    img = _apply_effects(img, p)

    img = np.clip(img, 0, 255).astype(np.uint8)
    return img


def params_is_default(p):
    """判断参数是否处于默认未调色状态。"""
    p = normalize_params(p)
    if p['enabled']:
        return False
    for grp in ('color', 'light', 'effect'):
        for key, _label, _lo, _hi, dflt in SLIDER_SPECS[grp]:
            if p[key] != dflt:
                return False
    if p['lut_path']:
        return False
    for c in HSL_COLORS:
        if any(p['hsl'][c][k] != 0 for k in ('h', 's', 'l')):
            return False
    for ch in CURVE_CHANNELS:
        if len(p['curves'][ch]) != 2:
            return False
        if p['curves'][ch][0] != [0, 0] or p['curves'][ch][1] != [255, 255]:
            return False
    return True
