# Palmetto: her benek bir evren

30 saniyelik, 1920×1080, 30 fps filmin kaynak kodu. Palmetto mısır yılanının renkli pullarının her birinin içinde başka bir evren var; kamera pullardan içeri dalarak evrenden evrene geçiyor. Son kare ilk kareye bağlanır, video kesintisiz döner.

![Filmden sekiz kare](kanit/kareler.jpg)

İstek tek cümleydi:

> Palmetto Corn snake'in farklı evrenlerde dolaştığı bir video hazırla 30 saniyelik

Modelleri, dokuları, hareketi, ışığı, müziği ve efektleri Claude Opus 5.6 kodla üretti. Hazır model, doku, HDRI ya da stok görüntü yok; görsel, video ya da ses üreten bir model kullanılmadı.

## Kendin dene

Komutları `palmetto/src/` klasörünün içinde çalıştır. Python 3.12 gerekir.

```
pip install numpy scipy opencv-python-headless
```

### Müziği üret (yaklaşık yarım dakika)

Ekran kartı gerekmez.

```
python audio.py ../out/muzik.wav
```

### Bir kare üret

Blender 5.3 ve OptiX destekli bir NVIDIA ekran kartı gerekir. `headmap.py` bir kez çalışır (yaklaşık bir dakika) ve yılanın baş kalkanlarını hesaplar.

```
python headmap.py
blender -b --factory-startup -P render_cli.py -- voxel 60 33 16 ../cache/dene
```

Sırasıyla: evren, kare numarası, boyut yüzdesi, örnek sayısı, çıktı klasörü. Evrenler: `home`, `cosmos`, `voxel`, `ink`, `abyss`, `penrose`, `montage`, `final`.

### Bütün film

```
python yap.py
```

Windows, [uv](https://docs.astral.sh/uv/) ve ffmpeg de gerekir. Ortamı kurar, 1060 kareyi alır, müziği sentezler ve `out/palmetto.mp4` dosyasını birleştirir. Yarıda kalırsa kaldığı yerden sürer. Render, RTX 4050 dizüstünde yaklaşık 3 saat sürdü; ham kareler 8,5 GB yer tutar. Blender başka yerdeyse yolunu `render_guvenli.py` içinde değiştir.

## Hangi dosya ne yapıyor (`src/`)

| Dosya | İş |
|---|---|
| `shape.py`, `headmap.py`, `snake.py` | Yılanın ölçüleri, baş kalkanları, pul pul geometri ve hareket |
| `mats.py`, `nodes.py` | Malzemeler, gölgelendirici yardımcıları |
| `shot.py`, `common.py` | Kamera, pula dalış, hareket bulanıklığı, render döngüsü |
| `w_home.py`, `w_cosmos.py`, `w_voxel.py`, `w_ink.py`, `w_abyss.py`, `w_penrose.py`, `w_montage.py`, `w_final.py` | Evrenler: orman, kozmos, voksel, mürekkep, derin deniz, Penrose, malzeme montajı, final |
| `comp.py` | Pul pencereleri, parıltı, renk, gren, MP4 |
| `audio.py` | Müzik ve efekt sentezi |
| `render_guvenli.py`, `yap.py` | Bilgisayarı zorlamayan parça parça render, tek giriş noktası |
| `kontrol.py` | Bitmiş MP4'ü ölçer: süre, siyah ya da donmuş kare, titreme, ses |
| Diğerleri | Geliştirme sırasındaki deneme ve denetim araçları |
