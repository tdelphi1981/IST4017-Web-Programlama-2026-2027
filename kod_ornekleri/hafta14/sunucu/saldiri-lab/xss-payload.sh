#!/usr/bin/env bash
# Depolanan XSS payload'unun API katmanında NASIL saklanıp döndüğünü
# gösterir; bkz. brifler/hafta11-brif.md Ünite 2.
#
# DİKKAT (ETİK/HUKUK NOTU): bu betik YALNIZCA öğrencinin KENDİ yerel Bilet
# Sistemi'ne karşı, eğitim amaçlı, savunmayı ÖĞRETMEK için tasarlanmıştır;
# başkasına ait, izinsiz bir sisteme karşı bu tekniklerin denenmesi
# HUKUKA AYKIRIDIR.

BASE_URL="http://127.0.0.1:8000"

# BEGIN xss_giris_yonetici
YONETICI_TOKEN=$(curl -s -X POST "$BASE_URL/auth/token" \
  -d "username=yonetici&password=yonetici123" \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
echo "(1) yönetici giriş yaptı, token alındı."
# END xss_giris_yonetici

# BEGIN xss_payload_etkinlik_olustur
curl -s -X POST "$BASE_URL/etkinlikler" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $YONETICI_TOKEN" \
  -d '{"baslik": "<img src=x onerror=alert(1)>", "tarih": "2026-11-14", "mekan": "Salon A", "kapasite": 50, "biletFiyati": 100}' > /dev/null
echo "(2) başlığında bir XSS payload'u olan etkinlik oluşturuldu."
# END xss_payload_etkinlik_olustur

# BEGIN xss_ham_cevap_goster
echo "(3) GET /etkinlikler ham cevabı:"
curl -s "$BASE_URL/etkinlikler" | python3 -m json.tool
# NOT: bu ham JSON'u DOĞRUDAN bir tarayıcıya YAZDIRIRSANIZ tehlikelidir;
# React {baslik} ile YAZINCA otomatik kaçışlar; bkz. istemci/src/
# bilesenler/EtkinlikKarti.tsx (Hf.4'ten değişmedi).
# END xss_ham_cevap_goster
