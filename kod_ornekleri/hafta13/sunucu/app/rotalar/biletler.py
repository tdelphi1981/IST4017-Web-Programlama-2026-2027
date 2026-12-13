"""Bilet CRUD rotaları — koltuk rezervasyonu iş kuralını uygular."""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from app.ayarlar import get_ayarlar
from app.bagimliliklar import get_current_admin, get_current_user, get_depo
from app.bildirim import bildirim_gonder
from app.depo import Depo
from app.modeller import Bilet, BiletOlustur
from app.orm_modeller import KullaniciDB
from app.ws.mesajlar import KoltukGuncellendiMesaji
from app.ws.yonetici import yonetici

# BEGIN biletler_router
router = APIRouter(prefix="/biletler", tags=["biletler"])
# END biletler_router


# BEGIN bilet_olustur
@router.post("", response_model=Bilet, status_code=201)
async def bilet_olustur(
    veri: BiletOlustur,
    background_tasks: BackgroundTasks,
    kullanici: KullaniciDB = Depends(get_current_user),
    depo: Depo = Depends(get_depo),
) -> Bilet:
    """`def`'ten `async def`'e DÖNER (Ünite 2/4): `depo.bilet_ekle(...)`
    (commit içerir, koltuğu `dolu` yapar) BAŞARIYLA döndükten SONRA hem
    `background_tasks.add_task(...)` bir bildirim SİMÜLASYONUNU kuyruğa
    EKLER (cevap döndükten SONRA çalışır, istemci BEKLEMEZ) hem `await
    yonetici.yayinla(...)` diğer izleyicileri HEMEN haberdar eder; bu iki
    çağrının SIRASI önemli değildir, ikisi de commit'ten SONRA, birbirinden
    BAĞIMSIZ işlerdir.
    """
    # BEGIN bilet_olustur_is_kurali
    koltuk = depo.koltuk_getir(veri.koltuk_id)
    if koltuk is None:
        raise HTTPException(status_code=404, detail="Koltuk bulunamadı")
    if koltuk.durum == "dolu":
        raise HTTPException(status_code=409, detail="Bu koltuk zaten satılmış")
    bilet = depo.bilet_ekle(veri, kullanici_id=kullanici.id)
    guncel_koltuk = depo.koltuk_guncelle(koltuk.id, "dolu")
    # END bilet_olustur_is_kurali

    # BEGIN bilet_olustur_bildirim_yayinla
    ayarlar = get_ayarlar()
    background_tasks.add_task(
        bildirim_gonder,
        bilet.id,
        f"{kullanici.kullanici_adi} bir bilet satın aldı",
        ayarlar.bildirim_klasoru,
    )
    await yonetici.yayinla(
        guncel_koltuk.etkinlik_id,
        KoltukGuncellendiMesaji(
            tip="koltuk_guncellendi",
            koltuk_id=guncel_koltuk.id,
            durum=guncel_koltuk.durum,
        ).model_dump(by_alias=True),
    )
    return bilet
    # END bilet_olustur_bildirim_yayinla
# END bilet_olustur


# BEGIN bilet_liste
@router.get("", response_model=list[Bilet])
def bilet_liste(
    _: KullaniciDB = Depends(get_current_admin),
    depo: Depo = Depends(get_depo),
) -> list[Bilet]:
    """TÜM biletleri döner — yalnızca yönetici."""
    return depo.bilet_listele()
# END bilet_liste


# BEGIN bilet_detay
@router.get("/{bilet_id}", response_model=Bilet)
def bilet_detay(
    bilet_id: int,
    kullanici: KullaniciDB = Depends(get_current_user),
    depo: Depo = Depends(get_depo),
) -> Bilet:
    """IDOR kapanışı (Hf.11 Ünite 1): bu rota Hf.6'dan Hf.10'a kadar
    HİÇBİR kimlik/sahiplik kontrolü İÇERMİYORDU; bilet id'lerini sırayla
    deneyen HERHANGİ bir istemci başka kullanıcıların bilet bilgilerini
    görebilirdi. Şimdi Hf.10 Ünite 3'ün sahiplik kontrolü deseni
    UYGULANIR: bilet BAŞKASININSA VE giriş yapan yönetici DEĞİLSE `403`
    (yönetici, `GET /biletler` liste rotasında zaten TÜM biletleri okuma
    yetkisine sahip olduğu için, tutarlılık için burada da izinlidir)."""
    bilet = depo.bilet_getir(bilet_id)
    if bilet is None:
        raise HTTPException(status_code=404, detail="Bilet bulunamadı")
    if bilet.kullanici_id != kullanici.id and kullanici.rol != "yonetici":
        raise HTTPException(status_code=403, detail="Bu bilet size ait değil")
    return bilet
# END bilet_detay


# BEGIN bilet_iptal
@router.delete("/{bilet_id}", status_code=204)
def bilet_iptal(
    bilet_id: int,
    kullanici: KullaniciDB = Depends(get_current_user),
    depo: Depo = Depends(get_depo),
) -> None:
    """Sahiplik kontrolü: bilet BULUNUR, `kullanici_id` giriş yapan
    kullanıcıyla EŞLEŞMİYORSA 403 ("bu bilet SENİN değil") — rol farkı
    gözetmeksizin (admin override YOK) herkese aynı kural uygulanır."""
    bilet = depo.bilet_getir(bilet_id)
    if bilet is None:
        raise HTTPException(status_code=404, detail="Bilet bulunamadı")
    if bilet.kullanici_id != kullanici.id:
        raise HTTPException(status_code=403, detail="Bu bilet size ait değil")
    depo.bilet_iptal_et(bilet_id)
# END bilet_iptal


# BEGIN biletlerim_router
# Prefiks'siz, İKİNCİ bir router — biletler_router'dan (prefix="/biletler")
# AYRI, tek bir rotaya (GET /biletlerim) ev sahipliği yapar.
biletlerim_router = APIRouter(tags=["biletler"])
# END biletlerim_router


# BEGIN biletlerim_liste
@biletlerim_router.get("/biletlerim", response_model=list[Bilet])
def biletlerim_liste(
    kullanici: KullaniciDB = Depends(get_current_user),
    depo: Depo = Depends(get_depo),
) -> list[Bilet]:
    """Giriş yapmış kullanıcının YALNIZ KENDİ biletlerini döner — sorgu
    parametresi YOKTUR, kimin biletleri isteniyorsa TOKEN belirler."""
    return depo.bilet_listele(kullanici_id=kullanici.id)
# END biletlerim_liste
