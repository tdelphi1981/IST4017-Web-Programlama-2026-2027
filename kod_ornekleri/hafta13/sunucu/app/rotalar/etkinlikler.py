"""Etkinlik CRUD rotaları."""

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query

from app.bagimliliklar import get_current_admin, get_depo
from app.depo import Depo
from app.modeller import Etkinlik, EtkinlikOlustur
from app.orm_modeller import KullaniciDB

# BEGIN etkinlikler_router
router = APIRouter(prefix="/etkinlikler", tags=["etkinlikler"])
# END etkinlikler_router


# BEGIN etkinlik_liste
@router.get("", response_model=list[Etkinlik])
def etkinlik_liste(
    mekan: str | None = None,
    sayfa: int = 1,
    boyut: int = Query(20, le=100),
    sirala: Literal["tarih", "baslik"] = "tarih",
    depo: Depo = Depends(get_depo),
) -> list[Etkinlik]:
    """`boyut` bir ÜST SINIR (le=100) alır; kaynak tüketimini önler.
    `sirala` yalnızca `Literal['tarih', 'baslik']` DEĞERLERİNİ kabul eder;
    ikisi de geçersiz bir istek SQL'e hiç ULAŞMADAN `422` ile REDDEDİLİR."""
    return depo.etkinlik_listele(sayfa=sayfa, boyut=boyut, mekan=mekan, sirala=sirala)
# END etkinlik_liste


# BEGIN etkinlik_detay
@router.get("/{etkinlik_id}", response_model=Etkinlik)
def etkinlik_detay(etkinlik_id: int, depo: Depo = Depends(get_depo)) -> Etkinlik:
    etkinlik = depo.etkinlik_getir(etkinlik_id)
    if etkinlik is None:
        raise HTTPException(status_code=404, detail="Etkinlik bulunamadı")
    return etkinlik
# END etkinlik_detay


# BEGIN etkinlik_olustur
@router.post("", response_model=Etkinlik, status_code=201)
def etkinlik_olustur(
    veri: EtkinlikOlustur,
    _: KullaniciDB = Depends(get_current_admin),
    depo: Depo = Depends(get_depo),
) -> Etkinlik:
    return depo.etkinlik_ekle(veri)
# END etkinlik_olustur


# BEGIN etkinlik_guncelle
@router.put("/{etkinlik_id}", response_model=Etkinlik)
def etkinlik_guncelle(
    etkinlik_id: int,
    veri: EtkinlikOlustur,
    _: KullaniciDB = Depends(get_current_admin),
    depo: Depo = Depends(get_depo),
) -> Etkinlik:
    etkinlik = depo.etkinlik_guncelle(etkinlik_id, veri)
    if etkinlik is None:
        raise HTTPException(status_code=404, detail="Etkinlik bulunamadı")
    return etkinlik
# END etkinlik_guncelle


# BEGIN etkinlik_sil
@router.delete("/{etkinlik_id}", status_code=204)
def etkinlik_sil(
    etkinlik_id: int,
    _: KullaniciDB = Depends(get_current_admin),
    depo: Depo = Depends(get_depo),
) -> None:
    sonuc = depo.etkinlik_sil(etkinlik_id)
    if sonuc == "bulunamadi":
        raise HTTPException(status_code=404, detail="Etkinlik bulunamadı")
    if sonuc == "aktif_bilet_var":
        raise HTTPException(
            status_code=409,
            detail="Bu etkinliğin satılmış biletleri var, önce iptal edilmelidir",
        )
# END etkinlik_sil
