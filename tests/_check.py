import cv2, numpy as np
raw = np.fromfile(r'C:\Users\hu\Pictures\豆包\三角叠层_软件色系_改色.png', dtype=np.uint8)
img = cv2.imdecode(raw, cv2.IMREAD_UNCHANGED)
print('shape', img.shape)
bgr = img[:, :, :3]; a = img[:, :, 3]
m = a > 128
print('color px', m.sum())
print('BGR mean', bgr[m].mean(0) if m.any() else 'none')
print('BGR min/max', bgr[m].min(0), bgr[m].max(0))
