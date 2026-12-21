import cv2, numpy as np
src = r'C:\Users\hu\AppData\Local\DoubaoWork\User Data\ClipboardTemp\f8d6e716-f032-412d-a26f-8e0f0a4c502f.png'
img = cv2.imread(src, cv2.IMREAD_UNCHANGED)
print('shape', img.shape, 'channels', img.shape[2] if img.ndim == 3 else 1)
bgr = img[:, :, :3]
hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
mask = (s > 25) & (v > 20)
print('hue min/max(彩色像素):', h[mask].min(), h[mask].max())
hist = np.bincount(h[mask], minlength=180)
top = np.argsort(hist)[::-1][:12]
print('top hues:', sorted(top.tolist()), 'counts:', hist[top].tolist())
print('sat range', s[mask].min(), s[mask].max(), 'val range', v[mask].min(), v[mask].max())
