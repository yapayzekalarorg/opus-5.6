#!/bin/bash
# bekle.sh <toplam kare> : toplam bu sayiya ulasinca, render durunca ya da ~9,5 dk dolunca cikar; son satirlari yazar
for i in $(seq 114); do t=$(sed 's/.*"tam": \([0-9]*\).*/\1/' ../cache/render_durum.json 2>/dev/null); [ "${t:-0}" -ge "$1" ] && break; [ -e ../cache/render.kilit ] || { echo "denetci calismiyor"; break; }; sleep 5; done
tail -${2:-3} ../cache/render_gunluk.txt; date +%T
