#!/usr/bin/env bash
# IDOR (Insecure Direct Object Reference) saldırı denemesi; bkz.
# brifler/hafta11-brif.md Ünite 1.
#
# DİKKAT (ETİK/HUKUK NOTU): bu betik YALNIZCA öğrencinin KENDİ yerel Bilet
# Sistemi'ne karşı, eğitim amaçlı, savunmayı ÖĞRETMEK için tasarlanmıştır;
# başkasına ait, izinsiz bir sisteme karşı bu tekniklerin denenmesi
# HUKUKA AYKIRIDIR.
#
# Önce sunucuyu başlatıp örnek verileri yükleyin:
#   uvicorn app.main:app --reload
#   python -m app.tohum
# ardından: bash saldiri-lab/idor.sh

BASE_URL="http://127.0.0.1:8000"

# BEGIN idor_giris_musteri1
MUSTERI1_TOKEN=$(curl -s -X POST "$BASE_URL/auth/token" \
  -d "username=musteri1&password=musteri123" \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
echo "(1) musteri1 giriş yaptı, token alındı."
# END idor_giris_musteri1

# BEGIN idor_bilet_satin_al
KOLTUK_ID=$(curl -s "$BASE_URL/etkinlikler/1/koltuklar" \
  | python3 -c 'import sys,json;koltuklar=json.load(sys.stdin);print(next(k["id"] for k in koltuklar if k["durum"]=="bos"))')
BILET_ID=$(curl -s -X POST "$BASE_URL/biletler" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $MUSTERI1_TOKEN" \
  -d "{\"koltukId\": $KOLTUK_ID}" \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')
echo "(2) musteri1 bilet satın aldı: bilet id = $BILET_ID"
# END idor_bilet_satin_al

# BEGIN idor_saldirgan_kayit_giris
curl -s -X POST "$BASE_URL/auth/kayit" \
  -H "Content-Type: application/json" \
  -d '{"kullaniciAdi": "saldirgan", "eposta": "saldirgan@ktu.edu.tr", "sifre": "saldirgan-sifre"}' > /dev/null
SALDIRGAN_TOKEN=$(curl -s -X POST "$BASE_URL/auth/token" \
  -d "username=saldirgan&password=saldirgan-sifre" \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
echo "(3) yeni bir 'saldirgan' hesabı açıldı, giriş yapıldı."
# END idor_saldirgan_kayit_giris

# BEGIN idor_saldiri_denemesi
echo "(4) saldirgan, musteri1'in bileti (id=$BILET_ID) üzerinde GET deniyor:"
curl -i "$BASE_URL/biletler/$BILET_ID" -H "Authorization: Bearer $SALDIRGAN_TOKEN"
# Beklenen: 403 Forbidden, gövdede bilet DETAYI (koltukId/kullaniciId/
# satinAlmaZamani) YOKTUR; sahiplik kontrolü IDOR saldırısını ENGELLER.
# END idor_saldiri_denemesi
