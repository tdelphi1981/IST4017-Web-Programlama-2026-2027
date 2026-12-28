#!/usr/bin/env bash
# Klasik SQL enjeksiyonu + sertleştirme denemeleri (ORM'in
# select().where() API'si + sıralama beyaz listesi + sayfalama üst
# sınırı); bkz. brifler/hafta11-brif.md Ünite 4.
#
# DİKKAT (ETİK/HUKUK NOTU): bu betik YALNIZCA öğrencinin KENDİ yerel Bilet
# Sistemi'ne karşı, eğitim amaçlı, savunmayı ÖĞRETMEK için tasarlanmıştır;
# başkasına ait, izinsiz bir sisteme karşı bu tekniklerin denenmesi
# HUKUKA AYKIRIDIR.

BASE_URL="http://127.0.0.1:8000"

# BEGIN sqli_mekan_payload_denemesi
echo "(1) mekan alanına bir SQLi payload'u:"
curl -i -G "$BASE_URL/etkinlikler" --data-urlencode "mekan=Salon' OR '1'='1"
# Boş (ya da yalnızca GERÇEKTEN bu ada eşit mekan) bir liste DÖNER; TÜM
# tablo SIZMAZ; ORM'in parametreli where() ifadesi payload'ı TEK bir
# DEĞER olarak ele alır, sorgunun YAPISINA HİÇ karışamaz.
# END sqli_mekan_payload_denemesi

# BEGIN sqli_siralama_beyaz_liste_denemesi
echo "(2) beyaz liste dışı bir sıralama denemesi:"
curl -i "$BASE_URL/etkinlikler?sirala=parola"
# 422 döner; 'parola', Literal['tarih', 'baslik'] beyaz listesinde YOKTUR.
# END sqli_siralama_beyaz_liste_denemesi

# BEGIN sqli_boyut_siniri_denemesi
echo "(3) aşırı bir sayfalama boyutu denemesi:"
curl -i "$BASE_URL/etkinlikler?boyut=999999"
# 422 döner; boyut, le=100 ÜST SINIRINI aşıyor.
# END sqli_boyut_siniri_denemesi
