"""Deneme karelerini tek sayfaya dizer: python gor.py <çıktı.jpg> <sütun> <exr klasörü> [kareler]"""
import sys, os, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kare import *
def bitir(e, poz=1., kar=0.):
    m = np.clip(e.get('filiz', 0 * e['rgb'][..., 0]), 0, 1)[..., None]; y = agx(e['rgb'], poz) * (1 - m) + srgb(e['rgb']) * m
    if 'parilti' in e: y = y + parilti(np.clip(e['filiz'], 0, 1)) * .8
    return np.clip(y, 0, 1)
if __name__ == '__main__':
    L = sorted(glob.glob(sys.argv[3] + '/????.exr'))
    if len(sys.argv) > 4: k = {f'{int(q):04d}' for q in sys.argv[4].split(',')}; L = [p for p in L if os.path.basename(p)[:4] in k]
    n = int(sys.argv[2]); T = [np.ascontiguousarray((bitir(oku(p)) * 255).astype('u1')[..., ::-1]) for p in L]
    for t, p in zip(T, L): cv2.putText(t, os.path.basename(p)[:4], (8, 22), 0, .6, (255, 255, 255), 2)
    while len(T) % n: T.append(T[0] * 0)
    I = np.vstack([np.hstack(T[i:i + n]) for i in range(0, len(T), n)]); w = int(os.environ.get('GEN', 2000)); I = cv2.resize(I, (w, I.shape[0] * w // I.shape[1]), interpolation=cv2.INTER_AREA) if I.shape[1] > w else I; cv2.imwrite(sys.argv[1], I, [1, 92])
