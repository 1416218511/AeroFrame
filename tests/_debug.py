import cv2, numpy as np
raw = np.fromfile(r'C:\Users\hu\Pictures\豆包\三角叠层_软件色系_改色.png', dtype=np.uint8)
img = cv2.imdecode(raw, cv2.IMREAD_UNCHANGED)
h0, w0 = img.shape[:2]
scale = 140.0 / h0
nw, nh = int(w0 * scale), 140
img2 = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)
bgr = img2[:, :, :3]; a = img2[:, :, 3]
m = a > 128
print('resize bgr mean', bgr[m].mean(0), 'a', a[m].mean())
base = np.full((nh, nw, 3), (238, 240, 242), np.uint8)
base = (base * (1 - a[:, :, None] / 255.0) + bgr * a[:, :, None] / 255.0).astype(np.uint8)
ok, buf = cv2.imencode('.png', base)
with open(r'C:\Users\hu\Pictures\豆包\_debug_base.png', 'wb') as f:
    f.write(buf.tobytes())
print('ok')
