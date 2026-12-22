# HAPŞU: Bıyıklı Filiz evrenler arasında

30 saniyelik videonun kaynak kodu. Görüntüyü, animasyonu, müziği ve sesleri Claude Opus 5.6 kodla üretti. Hazır görsel, video ya da ses kaydı yok; görsel, video ya da ses üreten bir model kullanılmadı.

![Sahnenin derinliği, Blender'dan çıkan ham kare ve videodaki son hâli](kanit/katmanlar.jpg)

Soldaki sütun sahnedeki her noktanın kameraya uzaklığı, ortadaki Blender'ın hesapladığı ham kare, sağdaki videodaki son hâli.

## Kendin dene

Komutları bu klasörün (`biyikli-filiz-hapsu/`) içinde çalıştır.

### Sesi üret (yaklaşık yarım dakika)

Python 3.12 yeterli, ekran kartı gerekmez.

```
pip install numpy scipy
python src/ses.py
```

`cache/ses.wav` oluşur: videonun 30 saniyelik müziği ve bütün efektleri. Betik hiçbir ses dosyası okumaz, dalga biçimini formülle hesaplar.

### Bir kare üret

Windows, NVIDIA ekran kartı ve Blender 5.3 gerekir. Boş bellek 1,15 GB altındaysa betik yer açılmasını bekler. Blender başka yerdeyse yolunu `src/b.py` içinde değiştir.

```
pip install numpy scipy opencv-python OpenEXR
python src/b.py evren.py ev 100 33 24
```

Sırasıyla: evren, kare numarası, boyut yüzdesi, örnek sayısı. Sonuç `cache/dene/ev/` klasörüne EXR olarak yazılır. `yun`, `neon`, `hamur`, `vitray` ve `teknik` de denenebilir. `karagoz` ve `ebru` önce kendi dokularını ister: `src/perde2d.py`, `src/ebru2d.py`.

### Bütün video

`python src/son.py` eksik dokuları, 1238 kareyi, sesi ve birleştirmeyi sırayla yapar. RTX 4050 dizüstünde birkaç saat sürer. ffmpeg de gerekir.

## Hangi dosya ne yapıyor

| Dosya | İş |
|---|---|
| `src/zaman.json`, `src/kurgu.py` | Zaman çizelgesi ve Filiz'in her karedeki duruşu |
| `src/ses.py` | Çalgılar, beste, hapşırık sesi, efektler, karışım |
| `src/filiz.py`, `src/cel.py` | Filiz'in iskeleti ve çizgi film görünümü |
| `src/e_ev.py`, `e_yun.py`, `e_karagoz.py`, `e_ebru.py`, `e_neon.py`, `e_halka.py` | Evrenler |
| `src/perde2d.py` | Karagöz kuklaları ve perde |
| `src/ebru2d.py` | Ebru: damla, tarak ve girdap hesabı |
| `src/birlestir.py` | Evren geçişleri, renk, parıltı, MP4 |
| `src/render.py`, `src/cek.py` | Parça parça, bilgisayarı zorlamayan render |
| `veri/` | Filiz'in 3D modeli ve koddan çıkan ara veriler |

## Açıkça söylemek gerekenler

- Bıyıklı Filiz'in ilk 2D tasarımı bu videodan önce GPT-6-Astra ile çizildi. Videoda o çizimler değil, Opus 5.6'nın hazırladığı 3D model (`veri/filiz.npz`) kullanıldı.
- Teknik çizim sahnesindeki yazılar Blender'ın kendi yazı tipiyle yazıldı.
- Yayınlanan videodan sonra üç dosyada küçük düzeltme yapıldı: `ebru2d.py`, `e_halka.py`, `birlestir.py`. Bu yüzden birkaç kare videodakinden az farklı çıkar.

## Kullanım

Kod incelenmek için paylaşıldı. Bıyıklı Filiz karakteri yapayzekalar.org'a aittir; karakter ve 3D modeli izinsiz kullanılamaz.
