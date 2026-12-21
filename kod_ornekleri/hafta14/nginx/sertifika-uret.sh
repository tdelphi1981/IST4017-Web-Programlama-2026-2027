#!/usr/bin/env bash
# Hf.12'den tasinan AYNI komut, bu kez cikti nginx/certs/ altina yazilir
# (docker-compose.yml bu klasoru nginx konteynerine salt-okunur baglar).
# YALNIZCA yerel gelistirme/deneme icindir; gercek bir uretim sitesinde
# sertifika guvenilen bir CA'dan (or. Let's Encrypt) alinir.
set -euo pipefail

mkdir -p "$(dirname "$0")/certs"

# BEGIN nginx_sertifika_uretimi
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout "$(dirname "$0")/certs/anahtar.pem" \
  -out "$(dirname "$0")/certs/sertifika.pem" \
  -days 365 -subj "/CN=localhost"
# END nginx_sertifika_uretimi

echo "Oluşturuldu: nginx/certs/anahtar.pem, nginx/certs/sertifika.pem (365 gün geçerli, YALNIZCA yerel deneme içindir)"
