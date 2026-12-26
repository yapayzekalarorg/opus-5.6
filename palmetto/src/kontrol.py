"""kontrol.py <video.mp4> <cikti klasoru> : bitmis MP4'un kendisini olcer. Tek ffmpeg sureciyle butun kareleri okur (kucultulmus), sonra temas sayfalari yazar.
Olcumler: sure/cozunurluk/fps/kare sayisi/akislar, siyah kare, donmus kare, kesme disi ani sicrama (A-B-A titreme dahil), ilk-son kare farki, ses duzeyi."""
import cv2, json, numpy as np, os, subprocess, sys
V, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); W, H = 640, 360; KES = [120, 240, 360, 480, 600, 720, 735, 750, 758, 765, 773, 780]
j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_read_frames,duration,sample_rate,channels,color_space:format=duration,size,bit_rate', '-of', 'json', V], capture_output=True, text=True, check=True).stdout)
for s in j['streams']: print({k: v for k, v in s.items() if k != 'disposition'})
print(j['format'])
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-i', V, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE); F = []
while len(b := p.stdout.read(W * H * 3)) == W * H * 3: F.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
F = np.stack(F); n = len(F); G = np.stack([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]).astype(np.float32); L = G.mean((1, 2)); print('kare', n, '| en karanlik', [(int(i), round(float(L[i]), 1)) for i in np.argsort(L)[:4]], '| siyah kare:', [int(i) for i in np.where(G.reshape(n, -1).max(1) < 24)[0]])
d1 = np.array([np.abs(G[i] - G[i - 1]).mean() for i in range(1, n)]); d2 = np.array([np.abs(G[i + 1] - G[i - 1]).mean() for i in range(1, n - 1)])
print('donmus kare ciftleri (fark<0.15):', [i + 1 for i in np.where(d1 < .15)[0]])
m = np.array([np.median(np.r_[d1[max(0, i - 5):i], d1[i + 1:i + 6]]) for i in range(len(d1))]); s = [(i + 1, round(float(d1[i]), 1), round(float(m[i]), 1)) for i in range(len(d1)) if d1[i] > 2.2 * m[i] + 2]
print('ani sicrama (kare, fark, komsu ortancasi):', s, '\n  kesme disinda:', [x for x in s if min(abs(x[0] - k) for k in KES) > 1])
aba = [i + 1 for i in range(n - 2) if min(d1[i], d1[i + 1]) > 3 and d2[i] < .45 * min(d1[i], d1[i + 1])]; print('A-B-A titreme adayi:', aba)
dl = np.diff(L); print('parlaklik titremesi (isaret degistiren >1.5):', [i + 1 for i in range(1, len(dl)) if dl[i] * dl[i - 1] < 0 and min(abs(dl[i]), abs(dl[i - 1])) > 1.5]); print('ilk-son kare farki', round(float(np.abs(G[0] - G[-1]).mean()), 2), '| tipik ardisik fark', round(float(np.median(d1)), 2))
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', V, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr.split('Summary:')[-1]; print(' '.join(r.split())[:330])
def sayfa(ad, L_, c=5, w=512):
    h = w * 9 // 16; T = []
    for k in L_: f = cv2.resize(F[k], (w, h), interpolation=cv2.INTER_AREA).copy(); cv2.putText(f, str(k), (8, 24), 0, .7, (0, 0, 0), 4); cv2.putText(f, str(k), (8, 24), 0, .7, (255, 255, 255), 1); T.append(f)
    while len(T) % c: T.append(T[0] * 0)
    cv2.imwrite(f'{O}/{ad}.png', np.vstack([np.hstack(T[i:i + c]) for i in range(0, len(T), c)]))
if n >= 900:
    A = list(range(0, 900, 9)); [sayfa(f'genel{q}', A[q * 25:q * 25 + 25]) for q in range(4)]
    sayfa('gecis1', [k + o for k in (120, 240, 360) for o in (-24, -16, -10, -6, -3, -2, -1, 0, 1, 4)]); sayfa('gecis2', [k + o for k in (480, 600, 720) for o in (-24, -16, -10, -6, -3, -2, -1, 0, 1, 4)])
    sayfa('montaj', [k + o for k in (735, 750, 758, 765, 773, 780) for o in (-2, -1, 0, 1, 2)]); sayfa('kapanis', list(range(780, 900, 6)) + [896, 897, 898, 899, 0])
