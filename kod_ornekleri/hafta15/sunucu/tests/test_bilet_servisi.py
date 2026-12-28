"""`BiletServisi`'nin BİRİM testleri: VT'siz, sahte (fake) depo nesneleriyle.

Bu dosya `TestClient` İTHAL ETMEZ, gerçek bir SQLite dosyası OLUŞTURMAZ -
`BiletServisi`'ni doğrudan Python içinde çağırır. Bu, servis katmanının
HTTP'den bağımsızlığının SOMUT, çalışan kanıtıdır (bkz. ders notu Ünite 1).
"""

import asyncio
from datetime import datetime

import pytest

from app.hatalar import KoltukBulunamadiHatasi, KoltukDoluHatasi
from app.modeller import Bilet, Koltuk
from app.servisler.bilet_servisi import BiletServisi


# BEGIN sahte_koltuk_deposu
class SahteKoltukDeposu:
    """Dict tabanlı, GERÇEK `KoltukDeposu` ile AYNI metot imzalarını
    taşıyan sahte (fake) depo - hiçbir SQLAlchemy/veritabanı bağlantısı
    kurmaz, yalnızca bir Python `dict`'te tutar."""

    def __init__(self, koltuklar: dict[int, Koltuk]) -> None:
        self._koltuklar = koltuklar

    def getir(self, koltuk_id: int) -> Koltuk | None:
        return self._koltuklar.get(koltuk_id)

    def durum_guncelle(self, koltuk_id: int, durum: str) -> Koltuk | None:
        koltuk = self._koltuklar.get(koltuk_id)
        if koltuk is None:
            return None
        guncel = koltuk.model_copy(update={"durum": durum})
        self._koltuklar[koltuk_id] = guncel
        return guncel
# END sahte_koltuk_deposu


# BEGIN sahte_bilet_deposu
class SahteBiletDeposu:
    """Dict tabanlı sahte `BiletDeposu` - `ekle` her çağrıda artan bir
    kimlikle yeni bir `Bilet` ekler."""

    def __init__(self) -> None:
        self._biletler: dict[int, Bilet] = {}
        self._sonraki_id = 1

    def ekle(self, koltuk_id: int, kullanici_id: int) -> Bilet:
        bilet = Bilet(
            id=self._sonraki_id,
            koltuk_id=koltuk_id,
            kullanici_id=kullanici_id,
            satin_alma_zamani=datetime.now().isoformat(),
            durum="olusturuldu",
        )
        self._biletler[bilet.id] = bilet
        self._sonraki_id += 1
        return bilet
# END sahte_bilet_deposu


# BEGIN sahte_yonetici
class SahteYonetici:
    """`yayinla` çağrılarını bir listeye kaydeden sahte WS bağlantı
    yöneticisi - gerçek bir WebSocket bağlantısı hiç açmaz."""

    def __init__(self) -> None:
        self.yayinlar: list[tuple[int, dict]] = []

    async def yayinla(self, etkinlik_id: int, mesaj: dict) -> None:
        self.yayinlar.append((etkinlik_id, mesaj))
# END sahte_yonetici


class SahteDb:
    """No-op `commit`/`rollback` - gerçek bir `Session` açmaz."""

    def commit(self) -> None:
        pass

    def rollback(self) -> None:
        pass


def _servis_kur(koltuk_durumu: str = "bos") -> tuple[BiletServisi, SahteYonetici]:
    koltuk = Koltuk(id=1, etkinlik_id=10, sira=1, koltuk_no=1, durum=koltuk_durumu)
    koltuk_depo = SahteKoltukDeposu({1: koltuk})
    bilet_depo = SahteBiletDeposu()
    yonetici = SahteYonetici()
    servis = BiletServisi(bilet_depo, koltuk_depo, SahteDb(), yonetici)
    return servis, yonetici


# BEGIN test_bilet_olustur_basarili
def test_bilet_olustur_basarili():
    servis, yonetici = _servis_kur()

    bilet = asyncio.run(servis.bilet_olustur(koltuk_id=1, kullanici_id=42))

    assert bilet.durum == "olusturuldu"
    assert bilet.kullanici_id == 42
    assert len(yonetici.yayinlar) == 1
# END test_bilet_olustur_basarili


# BEGIN test_koltuk_dolu_hatasi
def test_ikinci_rezervasyon_koltuk_dolu_hatasi():
    """Aynı koltuk için İKİNCİ bir `bilet_olustur` çağrısı, `TestClient`
    ithal edilmeden, gerçek bir veritabanı dosyası oluşturulmadan,
    milisaniyeler içinde `KoltukDoluHatasi` fırlatır."""
    servis, _ = _servis_kur()
    asyncio.run(servis.bilet_olustur(koltuk_id=1, kullanici_id=1))

    with pytest.raises(KoltukDoluHatasi):
        asyncio.run(servis.bilet_olustur(koltuk_id=1, kullanici_id=2))
# END test_koltuk_dolu_hatasi


# BEGIN test_koltuk_bulunamadi_hatasi
def test_bulunamayan_koltuk_hatasi():
    servis, _ = _servis_kur()

    with pytest.raises(KoltukBulunamadiHatasi):
        asyncio.run(servis.bilet_olustur(koltuk_id=999, kullanici_id=1))
# END test_koltuk_bulunamadi_hatasi
