"""Genel istisna işleyici: hata sızıntısını (OWASP A10:2025) önler.

`app/main.py`'ye `app.add_exception_handler(Exception, ...)` ile bağlanır.
FastAPI'nin kendi `HTTPException`/doğrulama işleyicileri (401/403/404/409/
422 gibi BİLİNÇLİ fırlatılan durumlar) bu genel işleyiciden ETKİLENMEZ;
Starlette, bir istisnanın SINIF hiyerarşisinde EN ÖZEL eşleşen işleyiciyi
seçer; bu işleyici yalnızca hiçbir yerde YAKALANMAMIŞ, BEKLENMEYEN
istisnalar (ör. bir programlama hatası) için devreye girer.
"""

import traceback

from fastapi import Request
from fastapi.responses import JSONResponse

from app.gunluk import logger


# BEGIN genel_hata_isleyici
async def genel_500_isleyici(request: Request, exc: Exception) -> JSONResponse:
    """Beklenmeyen HERHANGİ bir istisnayı yakalar; istemciye HER ZAMAN
    SABİT, genel bir mesajla `500` döner; ham `Traceback`/SQL metni ASLA
    sızmaz (saldırgana sistemin İÇ YAPISI hakkında ücretsiz bir harita
    VERMEZ).

    Gerçek hatanın DETAYI (traceback dahil) yalnızca SUNUCU günlüğüne
    `ERROR` seviyesiyle yazılır — istemciye dönen mesaj DEĞİŞMEZ (Hf.11'in
    `# TODO` yorumu burada tamamlanır).
    """
    logger.error(
        "beklenmeyen hata",
        extra={
            "yol": request.url.path,
            "metot": request.method,
            "hata_turu": type(exc).__name__,
            "iz": traceback.format_exc(),
        },
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Beklenmeyen bir hata oluştu"},
    )
# END genel_hata_isleyici
