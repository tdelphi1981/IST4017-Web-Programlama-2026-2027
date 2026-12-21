#!/usr/bin/env bash
# Bu komut, YALNIZCA yerel geliştirme için kendinden imzalı (self-signed)
# bir TLS sertifikası ve özel anahtarı üretir; bkz. brifler/hafta12-brif.md
# Ünite 1. GERÇEK bir üretim sitesinde ASLA kullanılmaz — gerçek bir
# dağıtımda sertifika, güvenilen bir sertifika yetkilisinden (CA, ör.
# Let's Encrypt/ACME) alınır (ileri referans: Hf.14, nginx).
set -euo pipefail

# BEGIN sertifika_uretimi
openssl req -x509 -newkey rsa:2048 -nodes \
  -keyout anahtar.pem -out sertifika.pem \
  -days 365 -subj "/CN=localhost"
# END sertifika_uretimi

echo "Oluşturuldu: anahtar.pem, sertifika.pem (365 gün geçerli, YALNIZCA yerel geliştirme içindir)"
