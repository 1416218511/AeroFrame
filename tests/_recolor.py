import cv2, numpy as np
src = r'C:\Users\hu\AppData\Local\DoubaoWork\User Data\ClipboardTemp\f8d6e716-f032-412d-a26f-8e0f0a4c502f.png'
out = r'C:\Users\hu\Pictures\豆包\三角叠层_软件色系_改色.png'

img = cv2.imread(src, cv2.IMREAD_UNCHANGED)
bgr = img[:, :, :3]
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

lo, hi = 22.0, 75.0
t = np.clip((h - lo) / (hi - lo), 0, 1)
# 目标软件邻近色: 青绿 H86 -> 深青 H98
h2 = 86.0 + t * 12.0
colored = (s > 25) & (v > 20)
h[colored] = h2[colored]
hsv[:, :, 0] = h
bgr2 = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

# 白底抠为透明
alpha = np.where((s > 25) & (v > 20), 255, 0).astype(np.uint8)
bgra = cv2.cvtColor(bgr2, cv2.COLOR_BGR2BGRA)
bgra[:, :, 3] = alpha
ok, buf = cv2.imencode('.png', bgra)
with open(out, 'wb') as f:
    f.write(buf.tobytes())
print('SAVED', out)
