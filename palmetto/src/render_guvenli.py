"""Guvenli, kaldigi yerden suren final render denetcisi (yalniz standart kutuphane).
Kullanim:  python render_guvenli.py            -> eksik butun kareleri sirayla alir
           python render_guvenli.py --olc      -> her cekimden tek kare alir, bellek tepe degerlerini yazar
           python render_guvenli.py --durum    -> yalniz durum tablosu
           python render_guvenli.py home ink   -> yalniz bu cekimler
Ayni anda tek Blender calisir (dusuk oncelik). Her parca ayri Blender surecidir; parcalar arasinda soguma arasi verilir.
Kareler ../cache/kare/<cekim>/NNNN.png olarak once _tmp adiyla yazilir, sonra adlandirilir; yarim ya da bozuk kare CRC ile bulunup yeniden alinir."""
import ctypes, json, os, struct, subprocess, sys, time, zlib
SRC = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.normpath(os.path.join(SRC, '..')); KARE = os.path.join(KOK, 'cache', 'kare'); NOT = os.path.join(KOK, 'NOTLAR.md'); KILIT = os.path.join(KOK, 'cache', 'render.kilit'); GUNLUK = os.path.join(KOK, 'cache', 'render_gunluk.txt'); DURUM = os.path.join(KOK, 'cache', 'render_durum.json')
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
# cekim: (ilk yerel kare, son+1, ornek sayisi, parca boyu)
CEKIM = dict(home=(0, 120, 64, 15), final=(-20, 120, 64, 15), cosmos=(-20, 120, 56, 18), abyss=(-20, 120, 56, 18), montage=(-20, 80, 64, 12), ink=(-20, 120, 32, 20), voxel=(-20, 120, 48, 25), penrose=(-20, 120, 40, 25))
SICAK, SERIN, ARA, RAM_DUR, TAKILMA = 80, 66, 25, .55, 420      # derece, derece, sn, GB, sn
dogru = {}                                                      # yol -> (boyut, mtime): CRC'si dogrulanmis kareler
class MS(ctypes.Structure): _fields_ = [('n', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in ('top', 'bos', 'ctop', 'cbos', 'v', 'vb', 'e')]
def ram(): m = MS(); m.n = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.bos / 2**30, m.cbos / 2**30
def gpu():
    try: a = subprocess.run(['nvidia-smi', '--query-gpu=memory.used,temperature.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True, timeout=20, creationflags=0x08000000).stdout.split(','); return float(a[0]), float(a[1])
    except Exception: return 0., 0.
def yaz(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True)
    with open(GUNLUK, 'a', encoding='utf-8') as f: f.write(s + '\n')
def saglam(p):
    """PNG bastan sona CRC denetimi + json okunabilir mi."""
    try:
        st = os.stat(p); k = (st.st_size, st.st_mtime)
        if dogru.get(p) == k: return True
        d = open(p, 'rb').read(); i = 8; son = b''
        if d[:8] != b'\x89PNG\r\n\x1a\n': return False
        while i + 12 <= len(d):
            n, t = struct.unpack('>I4s', d[i:i + 8]); c = d[i + 8 + n:i + 12 + n]
            if len(c) < 4 or zlib.crc32(d[i + 4:i + 8 + n]) != struct.unpack('>I', c)[0]: return False
            i += 12 + n; son = t
            if t == b'IEND': break
        json.load(open(p[:-4] + '.json', encoding='utf-8'))
        if son != b'IEND': return False
        dogru[p] = k; return True
    except Exception: return False
def eksik(c): a, b, _, _ = CEKIM[c]; return [k for k in range(a, b) if not saglam(os.path.join(KARE, c, f'{k + 100:04d}.png'))]
def aralik(L):
    o = []
    for k in L:
        if o and o[-1][1] == k - 1: o[-1][1] = k
        else: o.append([k, k])
    return ', '.join(f'{a}..{b}' if a != b else str(a) for a, b in o) or '-'
def notla(ek=''):
    T = []; top = tam = 0
    for c, (a, b, spp, _) in CEKIM.items(): e = eksik(c); n = b - a; top += n; tam += n - len(e); T.append(f'| {c} | {n - len(e)}/{n} | {spp} | {aralik(e)} |')
    blok = f'<!-- DURUM -->\nSon güncelleme: {time.strftime("%d.%m.%Y %H:%M")} — toplam **{tam}/{top}** kare tamam. {ek}\n\n| çekim | tamam | örnek | eksik yerel kareler |\n|---|---|---|---|\n' + '\n'.join(T) + '\n<!-- /DURUM -->'
    if os.path.exists(NOT):
        s = open(NOT, encoding='utf-8').read(); i, j = s.find('<!-- DURUM -->'), s.find('<!-- /DURUM -->')
        if i >= 0 and j > i: s = s[:i] + blok + s[j + 15:]; open(NOT + '.tmp', 'w', encoding='utf-8').write(s); os.replace(NOT + '.tmp', NOT)
    json.dump(dict(tam=tam, top=top, zaman=time.time()), open(DURUM, 'w')); return tam, top
def isaret(ad, var): p = os.path.join(KOK, 'cache', ad); (open(p, 'w').close() if var else os.path.exists(p) and os.remove(p))
def calistir(c, fr):
    """Bir parca. Donus: (alinan kare, bellek tepe MB, en dusuk bos RAM GB, en yuksek sicaklik, neden)"""
    isaret('BEKLE', False); isaret('DUR', False); d = os.path.join(KARE, c); os.makedirs(d, exist_ok=True); once = len(eksik(c))
    for k in fr:                                                     # var ama bozuk: sil ki yeniden alinsin
        q = os.path.join(d, f'{k + 100:04d}.png')
        if os.path.exists(q): os.remove(q)
    env = dict(os.environ, PALMETTO_KONTROL=os.path.join(KOK, 'cache')); lg = open(os.path.join(KOK, 'cache', 'blender_son.txt'), 'w')
    p = subprocess.Popen([BLENDER, '-b', '--factory-startup', '-P', os.path.join(SRC, 'render_cli.py'), '--', c, ','.join(map(str, fr)), '100', str(CEKIM[c][2]), KARE.replace('\\', '/'), 'atla'], cwd=SRC, stdout=lg, stderr=subprocess.STDOUT, env=env, creationflags=0x00004000 | 0x08000000)   # BELOW_NORMAL
    vm, rm, tm, son, bek, neden, dusuk = 0., 99., 0., time.time(), False, 'tamam', 0; say = lambda: sum(os.path.exists(os.path.join(d, f'{k + 100:04d}.png')) for k in fr); n0 = say()
    try:
        while p.poll() is None:
            time.sleep(4); v, t = gpu(); r, cb = ram(); vm, rm, tm = max(vm, v), min(rm, r), max(tm, t); n = say()
            if n != n0 or bek: n0, son = n, time.time()
            if t >= SICAK and not bek: isaret('BEKLE', True); bek = True; yaz(f'  {t:.0f} derece: ara veriliyor')
            elif bek and t <= SERIN: isaret('BEKLE', False); bek = False; yaz('  serinledi, devam')
            dusuk = dusuk + 1 if r < RAM_DUR else 0
            if dusuk >= 5 and neden == 'tamam': isaret('DUR', True); neden = f'bos RAM {r:.2f} GB, parca erken kapatildi'
            if v > 4600 and neden == 'tamam': isaret('DUR', True); neden = f'ekran karti bellegi {v:.0f} MB, parca erken kapatildi'
            if time.time() - son > TAKILMA: neden = 'takildi, surec kapatildi'; p.kill(); p.wait(); break
    finally:
        if p.poll() is None: p.kill(); p.wait()
        lg.close(); isaret('BEKLE', False); isaret('DUR', False)
    return once - len(eksik(c)), vm, rm, tm, neden
def canli(pid):
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not h: return False
    k = ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(k)); ctypes.windll.kernel32.CloseHandle(h); return k.value == 259
if __name__ == '__main__':
    A = sys.argv[1:]; os.makedirs(KARE, exist_ok=True)
    if '--durum' in A: print(notla()); print({c: aralik(eksik(c)) for c in CEKIM}); sys.exit()
    if os.path.exists(KILIT):
        try: eski = int(open(KILIT).read())
        except Exception: eski = 0
        if eski and canli(eski): print('Zaten calisan bir denetci var:', eski); sys.exit(1)
    open(KILIT, 'w').write(str(os.getpid())); S = [c for c in CEKIM if c in A] or list(CEKIM)
    try:
        yaz('BASLADI', ' '.join(A)); print(notla('Render sürüyor.')); bos = 0
        for c in S:
            while True:
                e = eksik(c)
                if '--olc' in A: e = [k for k in e if k == CEKIM[c][0] + (CEKIM[c][1] - CEKIM[c][0]) // 2]
                if not e: break
                for _ in range(60):                                  # baslamadan once: serin ve bellek uygun olsun
                    v, t = gpu(); r, cb = ram()
                    if t <= SERIN and r > 1.2 and v < 1500: break
                    time.sleep(10)
                fr = e[:CEKIM[c][3]]; T = time.time(); n, vm, rm, tm, neden = calistir(c, fr); tam, top = notla('Render sürüyor.')
                yaz(f'{c} {aralik(fr)}: {n} kare {time.time() - T:.0f}s | VRAM tepe {vm:.0f} MB | en dusuk bos RAM {rm:.2f} GB | {tm:.0f} C | {neden} | toplam {tam}/{top}')
                bos = bos + 1 if n == 0 else 0
                if bos >= 3: yaz('DURDU: ust uste 3 parca kare uretmedi, cache/blender_son.txt dosyasina bak'); notla('**Render durdu**, cache/blender_son.txt dosyasına bak.'); sys.exit(2)
                time.sleep(ARA)
                if '--olc' in A: break
        tam, top = notla('Render bitti.' if '--olc' not in A else ''); yaz('HEPSI_BITTI' if tam == top else 'SECILENLER_BITTI', tam, top)
    finally: os.path.exists(KILIT) and os.remove(KILIT)
