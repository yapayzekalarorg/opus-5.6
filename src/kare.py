"""EXR okuma ve ton eğrisi. Filiz'in çizgi film rengi ton eğrisinden geçmez (onaylı renkler korunur)."""
import numpy as np, OpenEXR, cv2
def oku(p):
    C = {}
    for q in OpenEXR.File(p, separate_channels=True).parts: C.update({k: v.pixels for k, v in q.channels.items()})
    g = lambda s: next((v.astype(np.float32) for k, v in C.items() if k.endswith(s) or k == s[-1]), None)
    return dict(rgb=np.stack([g('Combined.R'), g('Combined.G'), g('Combined.B')], -1), a=g('Combined.A'), **{k.split('.')[-2]: v.astype(np.float32) for k, v in C.items() if 'Combined' not in k and k.count('.') >= 1})
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)
_I = np.array([[.842479062253094, .0423282422610123, .0423756549057051], [.0784335999999992, .878468636469772, .0784336], [.0792237451477643, .0791661274605434, .879142973793104]]); _O = np.array([[1.19687900512017, -.0528968517574562, -.0529716355144438], [-.0980208811401368, 1.15190312990417, -.0980434501171241], [-.0990297440797205, -.0989611768448433, 1.15107367264116]])
def agx(x, poz=1., doy=1.25, guc=1.18):
    """AgX yaklaşığı (açık formüllü 6. derece eğri) + doygunluk/kontrast"""
    x = np.maximum(x * poz, 0) @ _I; x = np.clip((np.log2(np.maximum(x, 1e-10)) + 12.47393) / 16.5, 0, 1); x2 = x * x; x4 = x2 * x2; y = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + .4298 * x2 + .1191 * x - .00232
    y = np.clip(y, 0, 1) ** guc; l = (y @ np.array([.2126, .7152, .0722]))[..., None]; y = l + doy * (y - l); return np.clip(y @ _O, 0, 1)
def parilti(m, S=1.):
    """motor.js'teki Filiz parıltısı: maske bulanıklaştırılır, maskenin dışına eklenir"""
    h = m.shape[0] / 1080 * S; a = cv2.GaussianBlur(m, (0, 0), 5.5 * h); b = cv2.GaussianBlur(m, (0, 0), 17 * h); c = np.array([.05, .72, .40], np.float32); return (a * .34 + b * .30)[..., None] * c * (1 - m[..., None])
