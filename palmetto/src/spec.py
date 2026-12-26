"""Sesi kulak yerine gozle denetle: spektrogram + bolum seviyeleri."""
import sys, wave, numpy as np, cv2
w = wave.open(sys.argv[1]); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2) / 32768.; m = x.mean(1); n = 4096; hop = 960
S = np.array([np.abs(np.fft.rfft(m[i:i + n] * np.hanning(n))) for i in range(0, len(m) - n, hop)]).T; f = np.fft.rfftfreq(n, 1 / 48000); y = np.geomspace(30, 16000, 420); D = 20 * np.log10(np.array([S[np.argmin(abs(f - q))] for q in y]) + 1e-4); I = np.clip((D + 30) / 75, 0, 1)[::-1]; im = cv2.applyColorMap((cv2.resize(I, (1500, 420)) * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)
for s in (4, 8, 12, 16, 20, 24, 26): cv2.line(im, (s * 50, 0), (s * 50, 420), (255, 255, 255), 1)
cv2.imwrite(sys.argv[2], im); print('bolum RMS dB', {s: round(20 * np.log10(np.sqrt((x[s * 48000:e * 48000] ** 2).mean())), 1) for s, e in ((0, 4), (4, 8), (8, 12), (12, 16), (16, 20), (20, 24), (24, 26), (26, 30))}, 'dongu sicramasi', np.abs(x[0] - x[-1]).max().round(4), 'kirpilan', int((np.abs(x) > .995).sum()))
