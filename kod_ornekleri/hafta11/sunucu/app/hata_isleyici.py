"""Genel istisna işleyici: hata sızıntısını (OWASP A10:2025) önler.

`app/main.py`'ye `app.add_exception_handler(Exception, ...)` ile bağlanır.
FastAPI'nin kendi `HTTPException`/doğrulama işleyicileri (401/403/404/409/
422 gibi BİLİNÇLİ fırlatılan durumlar) bu genel işleyiciden ETKİLENMEZ;
Starlette, bir istisnanın SINIF hiyerarşisinde EN ÖZEL eşleşen işleyiciyi
seçer; bu işleyici yalnızca hiçbir yerde YAKALANMAMIŞ, BEKLENMEYEN
istisnalar (ör. bir programlama hatası) için devreye girer.
"""

from fastapi import Request
from fastapi.responses import JSONResponse


# BEGIN genel_hata_isleyici
async def genel_500_isleyici(request: Request, exc: Exception) -> JSONResponse:
    """Beklenmeyen HERHANGİ bir istisnayı yakalar; istemciye HER ZAMAN
    SABİT, genel bir mesajla `500` döner; ham `Traceback`/SQL metni ASLA
    sızmaz (saldırgana sistemin İÇ YAPISI hakkında ücretsiz bir harita
    VERMEZ).

    # TODO (Hf.12): `exc`'in GERÇEK detayı burada YAPILANDIRILMIŞ bir
    # günlükleyiciyle (dosyaya/merkezi bir sisteme, geliştiricinin
    # GÖREBİLECEĞİ ama kullanıcının GÖREMEYECEĞİ biçimde) kaydedilecek;
    # bu hafta hata hiçbir yere YAZILMAZ, yalnızca bu sabit mesaj döner.
    """
    return JSONResponse(
        status_code=500,
        content={"detail": "Beklenmeyen bir hata oluştu"},
    )
# END genel_hata_isleyici
