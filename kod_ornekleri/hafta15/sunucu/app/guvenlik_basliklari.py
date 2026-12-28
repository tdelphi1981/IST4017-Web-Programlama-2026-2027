"""Güvenlik başlıkları middleware'i - altı cevap başlığını EKLER.

KARAR: hazır bir paket (`secure`, `django-security` benzeri) yerine KENDİ
`BaseHTTPMiddleware` alt sınıfınız yazılır; altı başlığın TAMAMI STATİK,
sabit metin değerlerdir - bir paket bu kadar BASİT bir işi bir soyutlama
arkasına saklardı, oysa elle yazmak öğrenciye HER başlığın TAM OLARAK ne
yazdığını gösterir (Hf.11'in genel `Exception` işleyicisinde izlenen
"küçük mekanizmaları kendiniz yazın" deseninin devamı).
"""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


# BEGIN guvenlik_basliklari_middleware
class GuvenlikBasliklariMiddleware(BaseHTTPMiddleware):
    """Her cevaba (Hf.11'in genel `500` hata cevabı DAHİL) altı güvenlik
    başlığını ekler. Eklenme SIRASI/nedeni `app/main.py`'de açıklanır."""

    async def dispatch(self, request: Request, call_next) -> Response:
        cevap = await call_next(request)

        # default-src 'self': varsayılan olarak yalnızca AYNI origin'den
        # gelen kaynaklara izin verir. script-src 'self': script'ler için
        # aynı kuralı AÇIKÇA tekrarlar. frame-ancestors 'none': bu sayfanın
        # HİÇBİR çerçeveye gömülmesine izin vermez (clickjacking savunması,
        # X-Frame-Options'ın daha yeni karşılığı). Inline script/style
        # nonce/hash olmadıkça bu politikayla ÇALIŞTIRILMAZ; Vite'ın üretim
        # build'i zaten harici, hash'li dosyalar üretir.
        cevap.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; frame-ancestors 'none'"
        )
        # Tarayıcının bir dosyanın içerik türünü Content-Type'a bakmadan
        # "tahmin etmesini" (MIME sniffing) engeller.
        cevap.headers["X-Content-Type-Options"] = "nosniff"
        # Eski, geniş desteli clickjacking savunması; frame-ancestors ile
        # birlikte gönderilir (eski tarayıcı uyumluluğu için).
        cevap.headers["X-Frame-Options"] = "DENY"
        # Farklı bir siteye giderken yalnızca kökeni paylaşır, tam yolu
        # (ör. /etkinlikler/42) sızdırmaz.
        cevap.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        # Bilet Sistemi kamera/konum/mikrofon kullanmadığı için bu
        # özellikleri varsayılan olarak kapatır (derinlemesine savunma).
        cevap.headers["Permissions-Policy"] = (
            "geolocation=(), camera=(), microphone=()"
        )
        # Tarayıcıya "bundan sonra bu siteye her zaman HTTPS ile bağlan"
        # der; bir protokol düşürme (downgrade) saldırısını engeller.
        cevap.headers["Strict-Transport-Security"] = "max-age=31536000"
        # Hf.15, Ünite 4: API cevapları VARSAYILAN olarak kişisel/dinamik
        # veri taşır, ara önbelleklerde SAKLANMAMALIDIR - cevapta ZATEN bir
        # Cache-Control başlığı YOKSA (ör. GET /etkinlikler rotası KENDİ
        # başlığını önceden koymadıysa) bu varsayılan eklenir; rota kendi
        # başlığını koymuşsa (bkz. app/rotalar/etkinlikler.py) bu middleware
        # onu EZMEZ.
        if "Cache-Control" not in cevap.headers:
            cevap.headers["Cache-Control"] = "private, no-store"
        return cevap
# END guvenlik_basliklari_middleware
