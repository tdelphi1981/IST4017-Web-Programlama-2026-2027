"""Koltuk CRUD rotaları (bir etkinliğe bağlı olarak oluşturulur/listelenir).

İÇİNDE artık ne bir SQL sorgusu ne bir `IntegrityError`/WS yayın kodu
kalır - bir etkinliğin var olup olmadığını `EtkinlikServisi` (kendi
varlığının is kuralı), koltuğun kendisini `KoltukServisi` (kendi
varlığının is kuralı) doğrular; bu, "her servis yalnızca KENDİ varlığını
bilir" ayrımının rota düzeyindeki YANSIMASIDIR.
"""

from fastapi import APIRouter, Depends

from app.bagimliliklar import (
    get_current_admin,
    get_current_user,
    get_etkinlik_servisi,
    get_koltuk_servisi,
)
from app.modeller import Koltuk, KoltukDurumu, KoltukGuncelle, KoltukOlustur
from app.orm_modeller import KullaniciDB
from app.servisler.etkinlik_servisi import EtkinlikServisi
from app.servisler.koltuk_servisi import KoltukServisi

# BEGIN koltuklar_router
router = APIRouter(tags=["koltuklar"])
# END koltuklar_router


# BEGIN koltuk_olustur
@router.post(
    "/etkinlikler/{etkinlik_id}/koltuklar", response_model=Koltuk, status_code=201
)
def koltuk_olustur(
    etkinlik_id: int,
    veri: KoltukOlustur,
    _: KullaniciDB = Depends(get_current_admin),
    etkinlik_servisi: EtkinlikServisi = Depends(get_etkinlik_servisi),
    koltuk_servisi: KoltukServisi = Depends(get_koltuk_servisi),
) -> Koltuk:
    etkinlik_servisi.getir(etkinlik_id)  # yoksa EtkinlikBulunamadiHatasi fırlatır
    return koltuk_servisi.ekle(etkinlik_id, veri)
# END koltuk_olustur


# BEGIN koltuk_liste
@router.get("/etkinlikler/{etkinlik_id}/koltuklar", response_model=list[Koltuk])
def koltuk_liste(
    etkinlik_id: int,
    durum: KoltukDurumu | None = None,
    etkinlik_servisi: EtkinlikServisi = Depends(get_etkinlik_servisi),
    koltuk_servisi: KoltukServisi = Depends(get_koltuk_servisi),
) -> list[Koltuk]:
    etkinlik_servisi.getir(etkinlik_id)  # yoksa EtkinlikBulunamadiHatasi fırlatır
    return koltuk_servisi.listele(etkinlik_id, durum=durum)
# END koltuk_liste


# BEGIN koltuk_detay
@router.get("/koltuklar/{koltuk_id}", response_model=Koltuk)
def koltuk_detay(
    koltuk_id: int, koltuk_servisi: KoltukServisi = Depends(get_koltuk_servisi)
) -> Koltuk:
    return koltuk_servisi.getir(koltuk_id)
# END koltuk_detay


# BEGIN koltuk_durum_guncelle
@router.patch("/koltuklar/{koltuk_id}", response_model=Koltuk)
async def koltuk_durum_guncelle(
    koltuk_id: int,
    veri: KoltukGuncelle,
    _: KullaniciDB = Depends(get_current_user),
    koltuk_servisi: KoltukServisi = Depends(get_koltuk_servisi),
) -> Koltuk:
    """Koltuk YAZMA rotalarının İSTİSNASI: mekân kurulumu DEĞİL, müşterinin
    kendi rezervasyon sürecinin bir parçasıdır - yönetici yetkisi İSTEMEZ,
    yalnızca giriş yapmış olmak yeterlidir.

    Olay yayını (`await yonetici.yayinla(...)`) ARTIK `KoltukServisi.
    durum_guncelle`'nin İÇİNDE, `db.commit()` başarıyla döndükten HEMEN
    SONRA yapılır - bu rota yalnızca servisi çağırıp dönüşü iletir.
    """
    return await koltuk_servisi.durum_guncelle(koltuk_id, veri.durum)
# END koltuk_durum_guncelle


# BEGIN koltuk_sil
@router.delete("/koltuklar/{koltuk_id}", status_code=204)
def koltuk_sil(
    koltuk_id: int,
    _: KullaniciDB = Depends(get_current_admin),
    koltuk_servisi: KoltukServisi = Depends(get_koltuk_servisi),
) -> None:
    koltuk_servisi.sil(koltuk_id)
# END koltuk_sil
