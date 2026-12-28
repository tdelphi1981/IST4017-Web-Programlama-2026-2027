"""Etkinlik CRUD rotaları.

İÇİNDE hiçbir SQL sorgusu ya da iş kuralı YOKTUR - her fonksiyon yol/sorgu
parametrelerini okur, `Depends` ile servisi alır, servisi çağırır, dönen
değeri (ya da servisten fırlayan bir `AlanHatasi`'nin Ünite 3'ün merkezi
işleyicisine ulaşmasını) HTTP'ye çevirir (bkz. ders notu Ünite 1).
"""

from typing import Literal

from fastapi import APIRouter, Depends, Query, Response

from app.bagimliliklar import get_current_admin, get_etkinlik_servisi
from app.modeller import Etkinlik, EtkinlikOlustur, EtkinlikSayfasi
from app.orm_modeller import KullaniciDB
from app.servisler.etkinlik_servisi import EtkinlikServisi

# BEGIN etkinlikler_router
router = APIRouter(prefix="/etkinlikler", tags=["etkinlikler"])
# END etkinlikler_router


# BEGIN etkinlik_liste
@router.get("", response_model=EtkinlikSayfasi)
def etkinlik_liste(
    cevap: Response,
    mekan: str | None = None,
    sayfa: int = 1,
    boyut: int = Query(20, le=100),
    sirala: Literal["tarih", "baslik"] = "tarih",
    servis: EtkinlikServisi = Depends(get_etkinlik_servisi),
) -> EtkinlikSayfasi:
    """`boyut` bir ÜST SINIR (le=100) alır; kaynak tüketimini önler.
    `sirala` yalnızca `Literal['tarih', 'baslik']` DEĞERLERİNİ kabul eder;
    ikisi de geçersiz bir istek SQL'e hiç ULAŞMADAN `422` ile REDDEDİLİR.

    Ünite 4: bu rota kişisel/dinamik OLMAYAN, sık değişmeyen bir listeyi
    döndürdüğü için kendi `Cache-Control: no-cache` başlığını KOYAR -
    `GuvenlikBasliklariMiddleware`'in varsayılanı (`private, no-store`)
    yalnızca bu başlık YOKSA devreye girer, burada EZMEZ.
    """
    cevap.headers["Cache-Control"] = "no-cache"
    return servis.listele(sayfa=sayfa, boyut=boyut, mekan=mekan, sirala=sirala)
# END etkinlik_liste


# BEGIN etkinlik_detay
@router.get("/{etkinlik_id}", response_model=Etkinlik)
def etkinlik_detay(
    etkinlik_id: int, servis: EtkinlikServisi = Depends(get_etkinlik_servisi)
) -> Etkinlik:
    return servis.getir(etkinlik_id)
# END etkinlik_detay


# BEGIN etkinlik_olustur
@router.post("", response_model=Etkinlik, status_code=201)
def etkinlik_olustur(
    veri: EtkinlikOlustur,
    _: KullaniciDB = Depends(get_current_admin),
    servis: EtkinlikServisi = Depends(get_etkinlik_servisi),
) -> Etkinlik:
    return servis.olustur(veri)
# END etkinlik_olustur


# BEGIN etkinlik_guncelle
@router.put("/{etkinlik_id}", response_model=Etkinlik)
def etkinlik_guncelle(
    etkinlik_id: int,
    veri: EtkinlikOlustur,
    _: KullaniciDB = Depends(get_current_admin),
    servis: EtkinlikServisi = Depends(get_etkinlik_servisi),
) -> Etkinlik:
    return servis.guncelle(etkinlik_id, veri)
# END etkinlik_guncelle


# BEGIN etkinlik_sil
@router.delete("/{etkinlik_id}", status_code=204)
def etkinlik_sil(
    etkinlik_id: int,
    _: KullaniciDB = Depends(get_current_admin),
    servis: EtkinlikServisi = Depends(get_etkinlik_servisi),
) -> None:
    servis.sil(etkinlik_id)
# END etkinlik_sil
