"""bak.py <cikti.png> <sutun> <genislik> <cekim> <yerel kareler,virgullu> : ham kareleri tek tek kucultup temas sayfasi yapar (Blender calisirken guvenli, az bellek)"""
import cv2, numpy as np, sys
cv2.setNumThreads(1); o, c, w, s = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; h = w * 9 // 16; T = []
for k in sys.argv[5].split(','):
    im = cv2.imread(f'../cache/kare/{s}/{int(k) + 100:04d}.png', cv2.IMREAD_REDUCED_COLOR_2 if w <= 960 else 1); f = np.zeros((h, w, 3), np.uint8) if im is None else cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); cv2.putText(f, k, (8, 24), 0, .7, (0, 0, 0), 4); cv2.putText(f, k, (8, 24), 0, .7, (255, 255, 255), 1); T.append(f)
while len(T) % c: T.append(T[0] * 0)
cv2.imwrite(o, np.vstack([np.hstack(T[i:i + c]) for i in range(0, len(T), c)]))
