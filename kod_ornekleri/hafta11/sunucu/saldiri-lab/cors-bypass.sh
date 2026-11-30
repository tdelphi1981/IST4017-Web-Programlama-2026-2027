#!/usr/bin/env bash
# CORS'un bir TARAYICI politikası olup bir SUNUCU savunması OLMADIĞINI
# curl ile kanıtlar; bkz. brifler/hafta11-brif.md Ünite 3.
#
# DİKKAT (ETİK/HUKUK NOTU): bu betik YALNIZCA öğrencinin KENDİ yerel Bilet
# Sistemi'ne karşı, eğitim amaçlı, savunmayı ÖĞRETMEK için tasarlanmıştır;
# başkasına ait, izinsiz bir sisteme karşı bu tekniklerin denenmesi
# HUKUKA AYKIRIDIR.

BASE_URL="http://127.0.0.1:8000"

# BEGIN cors_izinsiz_origin_istegi
curl -i "$BASE_URL/etkinlikler" -H "Origin: http://kotu-site.com"
# END cors_izinsiz_origin_istegi

# BEGIN cors_cevap_analizi
# Yukarıdaki cevap YİNE 200 VE TAM veri İÇERİR; access-control-allow-origin
# başlığı ise ya EKSİKTİR ya da yalnızca izinli origin'e
# (http://localhost:5173) eşittir; kötü-site.com'a ASLA eşit DEĞİLDİR.
# SONUÇ: curl bir TARAYICI DEĞİLDİR, bu başlığı HİÇ dikkate ALMAZ;
# engelleme SUNUCUDA DEĞİL, TARAYICIDA gerçekleşirdi (gerçek bir tarayıcı
# aynı isteği fetch ile atsaydı, istek YİNE sunucuya giderdi ama tarayıcı
# cevabı JavaScript koduna okutturmazdı).
# END cors_cevap_analizi
