"""strip.py <klasor(k*.png)> <cikti.png> <x> <y> <w> <h> <kare...> : ayni bolgenin ardisik kareleri + farklari (titreme denetimi)"""
import cv2, numpy as np, sys
d, o, x, y, w, h = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); I = [cv2.imread(f'{d}/k{int(k):04d}.png')[y:y+h, x:x+w] for k in sys.argv[7:]]
D = [np.clip(cv2.absdiff(a, b).astype(int) * 3, 0, 255).astype(np.uint8) for a, b in zip(I[1:], I)] + [I[0] * 0]; cv2.imwrite(o, np.vstack([np.hstack(I), np.hstack(D)])); print('ortalama fark', [round(float(cv2.absdiff(a, b).mean()), 2) for a, b in zip(I[1:], I)])
