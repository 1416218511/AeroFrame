import os, sys
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, r'C:\Users\hu\Desktop\DJI-MOV-TO-PIC-EXPORT-V2-UI')
import numpy as np
import coloring

rng = np.random.default_rng(3)
frame = rng.integers(60, 200, (60, 80, 3), dtype=np.uint8)

# 一个把输出映射成偏红的 2x2x2 LUT: (size, arr rgb 0~255)
size = 2
arr = np.zeros((size, size, size, 3), dtype=np.float32)
arr[:, :, :, 0] = 230.0  # R
arr[:, :, :, 1] = 20.0
arr[:, :, :, 2] = 20.0
cache = {'red.cube': (size, arr)}

# 1) 调整组未勾 + 无 LUT -> 原图拷贝
p1 = coloring.default_params()
p1['enabled'] = False
out1 = coloring.apply_color(frame, p1, cache)
assert np.array_equal(out1, frame), '无 LUT 应返回原图'
print('case1 无LUT: 原图一致 OK')

# 2) 调整组未勾 + 选了 LUT -> 应套用 LUT(偏红), 与原图不同
p2 = coloring.default_params()
p2['enabled'] = False
p2['lut_path'] = 'red.cube'
p2['lut_strength'] = 100
out2 = coloring.apply_color(frame, p2, cache)
assert not np.array_equal(out2, frame), '未勾调整组也应套 LUT'
# 输出 R 通道应明显高于 B 通道
mean_r = out2[:, :, 2].mean()
mean_b = out2[:, :, 0].mean()
print(f'case2 未勾调整+LUT: meanR={mean_r:.1f} meanB={mean_b:.1f}')
assert mean_r > mean_b + 20, 'LUT 应偏红'

# 3) 勾了调整组 + LUT -> 同样套色
p3 = coloring.default_params()
p3['enabled'] = True
p3['lut_path'] = 'red.cube'
out3 = coloring.apply_color(frame, p3, cache)
assert not np.array_equal(out3, frame)
print('case3 勾选调整+LUT: 套色 OK')

# 4) 取消 LUT 组勾选 -> 不套 LUT, 回到原图
p4 = coloring.default_params()
p4['enabled'] = False
p4['lut_path'] = 'red.cube'
p4['lut_enabled'] = False
out4 = coloring.apply_color(frame, p4, cache)
assert np.array_equal(out4, frame), '取消 LUT 勾选应返回原图'
print('case4 取消LUT勾选: 原图一致 OK')
print('LUT APPLY SMOKE OK')
