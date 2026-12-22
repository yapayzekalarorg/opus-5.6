"""Birleştirme öncesi kuru koşu: 900 karenin istediği her EXR ve JSON var mı? Küçük boş görüntülerle bütün geçiş kodunu da çalıştırır."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np, birlestir as b
os.chdir(b.KOK); kay = sys.argv[1] if len(sys.argv) > 1 else 'cache/kare'; yok = []
def oku(p):
    if not (os.path.exists(p) and os.path.exists(p[:-4] + '.json')): yok.append(p); raise FileNotFoundError(p)
    z = np.zeros((54, 96), np.float32); return dict(rgb=np.zeros((54, 96, 3), np.float32) + .2, filiz=z, parilti=z, Depth=z + 3)
b.oku = oku; hata = 0
for k in range(900):
    try: b.kare(kay, k)
    except FileNotFoundError: pass
    except Exception as e: hata += 1; print(k, repr(e)[:160])
print('eksik', yok[:12], len(yok), 'hata', hata); sys.exit(bool(yok or hata))
