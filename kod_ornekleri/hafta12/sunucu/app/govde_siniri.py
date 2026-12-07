"""İstek gövdesi boyut sınırı — GLOBAL bir middleware.

Bu bir SQL enjeksiyonu değildir ama bir kaynak tüketimi (DoS'a yaklaşan)
riskidir: büyük bir JSON gövdesi sunucunun belleğini gereksiz yere
tüketir. Bu, tüm rotalara uygulanır (kaynak tüketimi TÜM uç noktalar
için geçerli bir endişedir) — Ünite 3'ün `?boyut=` üst sınırı (Hf.11'de
zaten eklenmişti) gibi, bu da aynı "kaynak tüketimi sertleştirmesi"
temasının bir başka örneğidir.
"""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.ayarlar import get_ayarlar


# BEGIN govde_siniri_middleware
class GovdeSiniriMiddleware(BaseHTTPMiddleware):
    """`Content-Length` başlığını (gövde HENÜZ okunmadan) kontrol eder;
    sınırı aşan istekleri gövdeyi hiç okumadan `413` ile reddeder."""

    async def dispatch(self, request: Request, call_next) -> Response:
        ayarlar = get_ayarlar()
        icerik_uzunlugu = request.headers.get("content-length")
        if icerik_uzunlugu is not None and int(icerik_uzunlugu) > ayarlar.govde_boyutu_limiti_bayt:
            return JSONResponse(
                status_code=413,
                content={"detail": "İstek gövdesi izin verilen azami boyutu aşıyor"},
            )
        return await call_next(request)
# END govde_siniri_middleware
