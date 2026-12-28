"""Yapılandırılmış (JSON) günlükleme + istek kimliği (request id).

Her günlük satırı tek satırlık bir JSON nesnesidir (düz metin yerine -
bir makine tarafından kolayca ayrıştırılabilir/aranabilir olması için).
NE loglanır: yol, metot, durum kodu, süre, istek kimliği, (varsa)
kullanıcının SAYISAL kimliği. ASLA loglanMAZ: şifre, JWT token'ın
kendisi, kişisel veri (kullanıcı adı/e-posta) - KVKK/GDPR'nin kişisel
verinin gereksiz yere saklanmaması ilkesiyle doğrudan ilgilidir.
"""

import json
import logging
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

# LogRecord'ın KENDİ, `logging` modülünün her kayda otomatik eklediği
# alanları - bunlar günlük satırına TEKRAR yazılmaz, yalnızca `extra=`
# ile EKLENEN alanlar (istek_id, yol, durum_kodu, event, ...) satıra geçer.
_STANDART_LOG_ALANLARI = frozenset(
    logging.LogRecord(
        "", logging.INFO, "", 0, "", (), None
    ).__dict__.keys()
) | {"message", "asctime", "taskName"}


# BEGIN json_formatter
class JSONFormatter(logging.Formatter):
    """Her log kaydını tek satırlık bir JSON nesnesine çevirir."""

    def format(self, kayit: logging.LogRecord) -> str:
        satir: dict[str, object] = {
            "zaman": self.formatTime(kayit, "%Y-%m-%dT%H:%M:%S"),
            "seviye": kayit.levelname,
            "mesaj": kayit.getMessage(),
        }
        for anahtar, deger in kayit.__dict__.items():
            if anahtar not in _STANDART_LOG_ALANLARI:
                satir[anahtar] = deger
        return json.dumps(satir, ensure_ascii=False)
# END json_formatter


# BEGIN gunlukleyici_kurulum
def gunlukleyiciyi_kur() -> logging.Logger:
    """`bilet_sistemi` adlı logger'ı JSON formatlayıcıyla, konsola (stdout)
    yazacak biçimde BİR KEZ kurar (üretimde bu çıktı bir dosyaya/merkezi
    bir günlük toplayıcıya yönlendirilir, bkz. brif)."""
    logger = logging.getLogger("bilet_sistemi")
    if not logger.handlers:
        isleyici = logging.StreamHandler()
        isleyici.setFormatter(JSONFormatter())
        logger.addHandler(isleyici)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger


logger = gunlukleyiciyi_kur()
# END gunlukleyici_kurulum


# BEGIN istek_gunluk_middleware
class IstekGunlukMiddleware(BaseHTTPMiddleware):
    """Her isteğe bir `istek_id` atar (istemci `X-Request-Id` göndermemişse
    `uuid4` üretir), bu kimliği cevap başlığında GERİ döner; isteği
    `INFO`, `401`/`403`/`429` gibi durumları `WARNING` + `event:
    "guvenlik_olayi"` alanıyla günlükler."""

    async def dispatch(self, request: Request, call_next) -> Response:
        # BEGIN istek_gunluk_middleware_id_zamanlama
        istek_id = request.headers.get("x-request-id", str(uuid.uuid4()))
        # Hf.15: kimlik artik `request.state.istek_id`'ye de yazilir - HTTP
        # isteği isleyen kod (routerlar, bagimliliklar, `app/hata_isleyici.
        # py`'deki dort isleyici) bu degere `call_next` icindeyken erisebilsin
        # diye; onceden yalniz cevap basligina yaziliyordu/okunuyordu.
        request.state.istek_id = istek_id
        baslangic = time.perf_counter()

        cevap = await call_next(request)

        sure_ms = round((time.perf_counter() - baslangic) * 1000, 2)
        cevap.headers["X-Request-Id"] = istek_id
        # END istek_gunluk_middleware_id_zamanlama

        # BEGIN istek_gunluk_middleware_gunlukle
        alanlar = {
            "istek_id": istek_id,
            "yol": request.url.path,
            "metot": request.method,
            "durum_kodu": cevap.status_code,
            "sure_ms": sure_ms,
        }
        if cevap.status_code in (401, 403, 429):
            logger.warning(
                "guvenlik olayi",
                extra={**alanlar, "event": "guvenlik_olayi"},
            )
        else:
            logger.info("istek tamamlandi", extra=alanlar)

        return cevap
        # END istek_gunluk_middleware_gunlukle
# END istek_gunluk_middleware
