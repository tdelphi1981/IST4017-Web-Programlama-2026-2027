"""Merkezi hata isleyicileri: DÖRT farklı hata kaynağını TEK bir cevap
biçimine indirger.

`{"hata": {"kod": str, "mesaj": str, "detay": ... | null, "istekId": str}}`
- Hf.6'dan beri farklı işleyicilerin ürettiği `{"detail": "..."}` biçimleri
(varsayılan `HTTPException` cevabı, Hf.11/12'nin `genel_500_isleyici`si)
burada TEK bir sözleşmeye toplanır. Dört işleyici Starlette'in kendi
istisna işleme mekanizmasına `app/main.py`'de kaydedilir; sıra ÖNEMLİ
DEĞİLDİR, Starlette bir istisnanın SINIF hiyerarşisinde EN ÖZEL eşleşen
işleyiciyi seçer.
"""

import traceback

from fastapi import HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.gunluk import logger
from app.hatalar import AlanHatasi


def _istek_id_al(request: Request) -> str:
    """`app/gunluk.py`'deki `IstekGunlukMiddleware`'in `request.state.
    istek_id`'ye yazdığı değeri okur; middleware herhangi bir nedenle
    devre dışıysa (ör. birim testte) "bilinmeyen" döner."""
    return getattr(request.state, "istek_id", "bilinmeyen")


# BEGIN hata_govdesi_olustur
def hata_govdesi_olustur(
    kod: str, mesaj: str, istek_id: str, detay: object | None = None
) -> dict:
    """Dört işleyicinin TAMAMININ ürettiği TEK zarf biçimini kurar."""
    return {
        "hata": {
            "kod": kod,
            "mesaj": mesaj,
            "detay": detay,
            "istekId": istek_id,
        }
    }
# END hata_govdesi_olustur


# BEGIN dogrulama_hatasi_isleyici
async def dogrulama_hatasi_isleyici(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """`422` - Pydantic/istek gövdesi doğrulama hataları; `detay` alanına
    hangi alanın NEDEN geçersiz olduğunu listeleyen ham hata listesi
    sığdırılır (FastAPI'nin varsayılan `{"detail": [...]}" biçimiyle AYNI
    içerik, yalnızca zarfın DIŞI değişir)."""
    return JSONResponse(
        status_code=422,
        content=hata_govdesi_olustur(
            kod="dogrulama_hatasi",
            mesaj="Gönderilen veri geçersiz",
            istek_id=_istek_id_al(request),
            detay=jsonable_encoder(exc.errors()),
        ),
    )
# END dogrulama_hatasi_isleyici


# BEGIN alan_hatasi_isleyici
async def alan_hatasi_isleyici(request: Request, exc: AlanHatasi) -> JSONResponse:
    """`404`/`409`/`403` - Ünite 1'in TÜM `AlanHatasi` alt sınıflarının
    HTTP'ye çevrildiği TEK nokta. `exc.durum_kodu`/`exc.kod`/`exc.mesaj`
    doğrudan servis katmanının fırlattığı istisnadan okunur - bu işleyici
    HANGİ alan hatasının fırlatıldığını BİLMEK ZORUNDA DEĞİLDİR."""
    return JSONResponse(
        status_code=exc.durum_kodu,
        content=hata_govdesi_olustur(
            kod=exc.kod, mesaj=exc.mesaj, istek_id=_istek_id_al(request)
        ),
    )
# END alan_hatasi_isleyici


# BEGIN http_hatasi_isleyici
async def http_hatasi_isleyici(request: Request, exc: HTTPException) -> JSONResponse:
    """`401`/`403`/`404`/`409`/`429` - `Depends(get_current_user)`/
    `get_current_admin`/`hiz_sinirlayici`/`KimlikServisi.giris_yap`'in
    fırlattığı MEVCUT `HTTPException`'ları AYNI zarfa sokar; `exc.headers`
    (ör. `WWW-Authenticate`, `Retry-After`) AYNEN korunur."""
    kod = "yetkisiz" if exc.status_code in (401, 403) else "istek_hatasi"
    return JSONResponse(
        status_code=exc.status_code,
        content=hata_govdesi_olustur(
            kod=kod, mesaj=str(exc.detail), istek_id=_istek_id_al(request)
        ),
        headers=exc.headers,
    )
# END http_hatasi_isleyici


# BEGIN genel_hata_isleyici
async def genel_500_isleyici(request: Request, exc: Exception) -> JSONResponse:
    """Beklenmeyen HERHANGİ bir istisnayı yakalar; istemciye HER ZAMAN
    SABİT, genel bir mesajla `500` döner; ham `Traceback`/SQL metni ASLA
    sızmaz (saldırgana sistemin İÇ YAPISI hakkında ücretsiz bir harita
    VERMEZ).

    Gerçek hatanın DETAYI (traceback dahil) yalnızca SUNUCU günlüğüne
    `ERROR` seviyesiyle yazılır; cevap gövdesi ARTIK diğer üç işleyiciyle
    AYNI zarfı taşır, AYRICA `istekId` içerir (destek talebiyle
    eşleştirme, bkz. ders notu Ünite 3).
    """
    # BEGIN genel_hata_isleyici_gunlukle
    istek_id = _istek_id_al(request)
    logger.error(
        "beklenmeyen hata",
        extra={
            "yol": request.url.path,
            "metot": request.method,
            "hata_turu": type(exc).__name__,
            "istek_id": istek_id,
            "iz": traceback.format_exc(),
        },
    )
    # END genel_hata_isleyici_gunlukle
    # BEGIN genel_hata_isleyici_don
    return JSONResponse(
        status_code=500,
        content=hata_govdesi_olustur(
            kod="sunucu_hatasi",
            mesaj="Beklenmeyen bir hata oluştu",
            istek_id=istek_id,
        ),
    )
    # END genel_hata_isleyici_don
# END genel_hata_isleyici
