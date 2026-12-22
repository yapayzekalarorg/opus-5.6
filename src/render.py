"""Güvenli, kaldığı yerden süren render.
python src/render.py --hedef cache/taslak --yuzde 33 --carpan .4 [--adim 1]   taslak
python src/render.py                                                            son (1920x1080)
python src/render.py --durum | --olc
Tek Blender, düşük öncelik, kart-kilidi, parça arası soğuma, 80 °C'de duraklama, RAM/VRAM sınırı. Günlük: cache/gunluk.txt"""
import sys, os, argparse, subprocess, time, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cek
from cek import yaz, ram, gpu, KOK, CACHE
BL = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
ORNEK = dict(ev=56, dongu=56, yun=48, karagoz=32, ebru=40, neon=56, hamur=40, vitray=40, teknik=20); PARCA = dict(ev=24, dongu=14, yun=20, karagoz=40, ebru=20, neon=24, hamur=24, vitray=30, teknik=40)
IS = [('ev', 0, 143), ('yun', 120, 257), ('karagoz', 246, 360), ('ebru', 361, 504), ('neon', 480, 627), ('hamur', 600, 674), ('vitray', 630, 693), ('teknik', 645, 709), ('yun', 660, 716), ('ev', 690, 893), ('hamur', 870, 899), ('vitray', 876, 899), ('teknik', 882, 899), ('dongu', -12, -1)]
ad_ = lambda k: f'{k + (1000 if k < 0 else 0):04d}'
def var(d, e, k): p = f'{d}/{e}/{ad_(k)}'; return os.path.exists(p + '.exr') and os.path.exists(p + '.json') and os.path.getsize(p + '.exr') > 9000
def liste(adim=1): return [(e, k) for e, a, b in IS for k in range(a, b + 1) if k % adim == 0]
def notla(d, adim=1):
    L = liste(adim); T = sum(var(d, e, k) for e, k in L); p = os.path.join(KOK, 'NOTLAR.md'); s = open(p, encoding='utf8').read(); i, j = s.find('<!-- DURUM -->'), s.find('<!-- /DURUM -->'); b = f'<!-- DURUM -->\nSon render ({os.path.relpath(d, KOK)}): **{T}/{len(L)}** kare, {time.strftime("%d.%m.%Y %H:%M")}\n<!-- /DURUM -->'
    if i >= 0: open(p + '.tmp', 'w', encoding='utf8').write(s[:i] + b + s[j + 15:]); os.replace(p + '.tmp', p)
    return T, len(L)
def bayrak(ad, v): p = os.path.join(CACHE, ad); open(p, 'w').close() if v else (os.path.exists(p) and os.remove(p))
def parca(d, e, ks, yuzde, carpan):
    bayrak('BEKLE', 0); bayrak('DUR', 0); out = f'{d}/{e}'; mod = 'ev' if e == 'dongu' else e; env = dict(os.environ, KONTROL=CACHE); lg = open(os.path.join(CACHE, 'blender_son.txt'), 'w'); T = time.time()
    p = subprocess.Popen([BL, '-b', '--factory-startup', '-P', os.path.join(cek.SRC, 'evren.py'), '--', mod, ','.join(map(str, ks)), str(yuzde), str(max(6, int(ORNEK[e] * carpan))), out], stdout=lg, stderr=subprocess.STDOUT, env=env, creationflags=0x4000 | 0x08000000)
    say = lambda: sum(var(d, e, k) for k in ks); n0 = n = say(); son = time.time(); vm = tm = 0; rm = 99; bek = False; az = 0; neden = 'tamam'
    try:
        while p.poll() is None:
            time.sleep(3); v, t = gpu(); r = ram(); vm, tm, rm = max(vm, v), max(tm, t), min(rm, r); m = say()
            if m != n or bek: n, son = m, time.time()
            if t >= 80 and not bek: bayrak('BEKLE', 1); bek = True; yaz(f'{t:.0f} C: ara')
            elif bek and t <= 66: bayrak('BEKLE', 0); bek = False
            az = az + 1 if r < .50 else 0
            if az >= 4 and neden == 'tamam': bayrak('DUR', 1); neden = f'RAM {r:.2f}'
            if v > 4600 and neden == 'tamam': bayrak('DUR', 1); neden = f'VRAM {v:.0f}'
            if time.time() - son > 420: neden = 'takildi'; p.kill(); p.wait(); break
    finally:
        if p.poll() is None: p.kill(); p.wait()
        lg.close(); bayrak('BEKLE', 0); bayrak('DUR', 0)
    n = say() - n0; yaz(f'{e} {ks[0]}..{ks[-1]}: {n} kare {time.time() - T:.0f}s | VRAM {vm:.0f} MB {tm:.0f} C, en az RAM {rm:.2f} | {neden}'); return n
def calis(d, yuzde, carpan, adim, ara, yalniz=None):
    os.makedirs(d, exist_ok=True); bos = 0; T0 = time.time()
    while True:
        E = [(e, k) for e, k in liste(adim) if not var(d, e, k) and (not yalniz or e in yalniz)]
        if not E: break
        e = E[0][0]; ks = [E[0][1]]
        for q, k in E[1:]:
            if q != e or k - ks[-1] > 3 * adim or len(ks) >= PARCA[e] * (3 if yuzde < 60 else 1): break
            ks.append(k)
        cek.al(20000)
        try: n = parca(d, e, ks, yuzde, carpan)
        finally: cek.birak()
        notla(d, adim); bos = bos + 1 if n == 0 else 0
        if bos >= 3: yaz('DURDU: uc parca bos, cache/blender_son.txt dosyasina bak'); sys.exit(2)
        time.sleep(ara)
    yaz(f'RENDER_BITTI {time.time() - T0:.0f}s')
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); A = ap.add_argument; A('--hedef', default='cache/kare'); A('--yuzde', type=int, default=100); A('--carpan', type=float, default=1.); A('--adim', type=int, default=1); A('--ara', type=float, default=20); A('--durum', action='store_true'); A('--yalniz'); a = ap.parse_args(); d = os.path.join(KOK, *a.hedef.split('/')).replace('\\', '/')
    if a.durum: print({e: sum(not var(d, q, k) for q, k in liste(a.adim) if q == e) for e in ORNEK}, notla(d, a.adim)); sys.exit()
    calis(d, a.yuzde, a.carpan, a.adim, a.ara, a.yalniz.split(',') if a.yalniz else None)
