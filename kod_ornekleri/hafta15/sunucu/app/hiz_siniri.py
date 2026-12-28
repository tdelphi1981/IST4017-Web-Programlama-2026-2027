"""Sabit pencere (fixed window) hız sınırlayıcı.

KARAR: `slowapi` (PyPI, güncel sürüm `0.1.10`) GİBİ hazır bir paket
DEĞİL, kendi `Depends` fonksiyonunuz. Sınırlama bir middleware DEĞİL,
yalnızca `/auth/token` rotasına bağlı bir bağımlılıktır — yalnız BU rota
kaba kuvvete AÇIKTIR, global bir middleware HER isteği gereksiz yere
YAVAŞLATIRDI.

İPUCU: bu sözlük TEK bir süreç İÇİNDE bellekte tutulur; birden fazla
konteyner/süreç çalıştırılsaydı (Hf.14) her sürecin KENDİ sayacı olurdu
ve sınırlama tutarsız hâle gelirdi — gerçek bir üretim sisteminde bu
sayaç paylaşılan bir depoda (ör. Redis) tutulur; bu, bu dersin kapsamı
dışındadır.
"""

import time

from fastapi import HTTPException, Request, status

from app.ayarlar import get_ayarlar

# BEGIN hiz_siniri_deposu
# anahtar: istemci IP'si; değer: (pencerede yapılan deneme sayısı,
# pencerenin başladığı zaman damgası [time.time()]).
hiz_siniri_deposu: dict[str, tuple[int, float]] = {}
# END hiz_siniri_deposu


# BEGIN hiz_sinirlayici_fonksiyonu
def hiz_sinirlayici(request: Request) -> None:
    """`/auth/token` rotasına `Depends(hiz_sinirlayici)` ile bağlanır.

    Mevcut zamanı kontrol eder; pencere DOLMUŞSA sayacı SIFIRLAR; sınır
    AŞILMIŞSA `429` fırlatır (bir `Retry-After` başlığıyla birlikte).
    """
    ayarlar = get_ayarlar()
    anahtar = request.client.host if request.client else "bilinmeyen"
    simdi = time.time()

    sayac, pencere_baslangici = hiz_siniri_deposu.get(anahtar, (0, simdi))
    if simdi - pencere_baslangici >= ayarlar.hiz_siniri_pencere_saniye:
        sayac, pencere_baslangici = 0, simdi

    sayac += 1
    hiz_siniri_deposu[anahtar] = (sayac, pencere_baslangici)

    if sayac > ayarlar.hiz_siniri_max_deneme:
        kalan_saniye = ayarlar.hiz_siniri_pencere_saniye - (simdi - pencere_baslangici)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Çok fazla deneme yapıldı, lütfen daha sonra tekrar deneyin",
            headers={"Retry-After": str(max(int(kalan_saniye), 1))},
        )
# END hiz_sinirlayici_fonksiyonu
