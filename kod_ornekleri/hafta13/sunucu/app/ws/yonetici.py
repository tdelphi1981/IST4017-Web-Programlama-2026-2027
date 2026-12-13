"""Etkinlik başına aktif WebSocket bağlantılarını tutan bağlantı yöneticisi.

TEK bir süreç içinde bellekte çalışır (ipucu: Hf.14'te birden fazla
konteynerle yatay ölçeklendiğinizde her sürecin KENDİ bağlantı kümesi
olacağı (Hf.12'nin hız sınırı sayacıyla PARALEL bir kısıt) bu dersin
kapsamı dışındadır, yalnız ismen anılır: Redis pub/sub gibi paylaşılan bir
mesaj veriyolu).
"""

from fastapi import WebSocket


# BEGIN baglanti_yoneticisi_sinifi
class BaglantiYoneticisi:
    """`etkinlik_id -> o etkinliği izleyen aktif WebSocket kümesi` eşlemesini
    tutar."""

    # BEGIN baglanti_yoneticisi_temel
    def __init__(self) -> None:
        self._baglantilar: dict[int, set[WebSocket]] = {}

    def baglan(self, etkinlik_id: int, websocket: WebSocket) -> None:
        """Bağlantıyı kümeye ekler; çağrıldığında bağlantı ZATEN
        `accept()` edilmiş OLMALIDIR."""
        self._baglantilar.setdefault(etkinlik_id, set()).add(websocket)

    def ayril(self, etkinlik_id: int, websocket: WebSocket) -> None:
        """Bağlantıyı kümeden çıkarır; küme boş kalırsa sözlükten de
        silinir (bellekte sonsuza kadar biriken boş kümeler bırakmamak
        için)."""
        kume = self._baglantilar.get(etkinlik_id)
        if kume is None:
            return
        kume.discard(websocket)
        if not kume:
            del self._baglantilar[etkinlik_id]
    # END baglanti_yoneticisi_temel

    # BEGIN baglanti_yoneticisi_yayinla
    async def yayinla(self, etkinlik_id: int, mesaj: dict) -> None:
        """O etkinliğin kümesindeki HER bağlantıya `mesaj`ı gönderir.

        Kopuk bir bağlantıya gönderim BAŞARISIZ olursa (istemci zaten
        ayrılmış ama sunucu henüz `WebSocketDisconnect`'i YAKALAMAMIŞ
        olabilir) o bağlantı sessizce kümeden çıkarılır; yayın diğer
        bağlantılara ULAŞMAYA devam eder.
        """
        kume = self._baglantilar.get(etkinlik_id)
        if not kume:
            return
        kopuk_baglantilar: set[WebSocket] = set()
        for baglanti in kume:
            try:
                await baglanti.send_json(mesaj)
            except Exception:  # noqa: BLE001 (herhangi bir gönderim hatası "kopuk" sayılır)
                kopuk_baglantilar.add(baglanti)
        for baglanti in kopuk_baglantilar:
            self.ayril(etkinlik_id, baglanti)
    # END baglanti_yoneticisi_yayinla
# END baglanti_yoneticisi_sinifi


# BEGIN baglanti_yoneticisi_ornek
# Modül düzeyinde TEK bir örnek (singleton): hem app/ws/rotalar.py hem
# app/rotalar/koltuklar.py/app/rotalar/biletler.py bunu İÇE AKTARIR.
yonetici = BaglantiYoneticisi()
# END baglanti_yoneticisi_ornek
