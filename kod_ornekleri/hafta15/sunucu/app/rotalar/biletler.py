"""Bilet CRUD rotaları - koltuk rezervasyonu iş kuralı artık `BiletServisi`'ndedir."""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from app.ayarlar import get_ayarlar
from app.bagimliliklar import get_bilet_servisi, get_current_admin, get_current_user
from app.bildirim import bildirim_gonder
from app.modeller import Bilet, BiletOlustur
from app.orm_modeller import KullaniciDB
from app.servisler.bilet_servisi import BiletServisi

# BEGIN biletler_router
router = APIRouter(prefix="/biletler", tags=["biletler"])
# END biletler_router


# BEGIN bilet_olustur
@router.post("", response_model=Bilet, status_code=201)
async def bilet_olustur(
    veri: BiletOlustur,
    background_tasks: BackgroundTasks,
    kullanici: KullaniciDB = Depends(get_current_user),
    servis: BiletServisi = Depends(get_bilet_servisi),
) -> Bilet:
    """Koltuk kontrolü, transaction yönetimi VE WS yayını artık
    `BiletServisi.bilet_olustur`'un içindedir (bkz. ders notu Ünite 1); bu
    rota yalnızca `BackgroundTasks` zamanlamasını (HTTP'ye özgü, Starlette'in
    istek/cevap yaşam döngüsüne bağlı bir taşıyıcı) üstlenir - servis dönüşü
    (oluşturulan bilet) ÜZERİNDEN, cevap döndükten SONRA çalışacak bir
    bildirim görevi kuyruğa eklenir.
    """
    bilet = await servis.bilet_olustur(veri.koltuk_id, kullanici.id)

    ayarlar = get_ayarlar()
    background_tasks.add_task(
        bildirim_gonder,
        bilet.id,
        f"{kullanici.kullanici_adi} bir bilet satın aldı",
        ayarlar.bildirim_klasoru,
    )
    return bilet
# END bilet_olustur


# BEGIN bilet_liste
@router.get("", response_model=list[Bilet])
def bilet_liste(
    _: KullaniciDB = Depends(get_current_admin),
    servis: BiletServisi = Depends(get_bilet_servisi),
) -> list[Bilet]:
    """TÜM biletleri döner - yalnızca yönetici."""
    return servis.listele()
# END bilet_liste


# BEGIN bilet_detay
@router.get("/{bilet_id}", response_model=Bilet)
def bilet_detay(
    bilet_id: int,
    kullanici: KullaniciDB = Depends(get_current_user),
    servis: BiletServisi = Depends(get_bilet_servisi),
) -> Bilet:
    """IDOR kapanışı (Hf.11 Ünite 1): bilet BAŞKASININSA VE giriş yapan
    yönetici DEĞİLSE `403` (yönetici, `GET /biletler` liste rotasında
    zaten TÜM biletleri okuma yetkisine sahip olduğu için, tutarlılık için
    burada da izinlidir) - bu kontrol HALA rotadadır çünkü rol tabanlı bir
    OKUMA izni, bir alan kuralı DEĞİL, bir yetki (authorization)
    kararıdır."""
    bilet = servis.getir(bilet_id)
    if bilet.kullanici_id != kullanici.id and kullanici.rol != "yonetici":
        raise HTTPException(status_code=403, detail="Bu bilet size ait değil")
    return bilet
# END bilet_detay


# BEGIN bilet_iptal
@router.delete("/{bilet_id}", status_code=204)
def bilet_iptal(
    bilet_id: int,
    kullanici: KullaniciDB = Depends(get_current_user),
    servis: BiletServisi = Depends(get_bilet_servisi),
) -> None:
    servis.iptal_et(bilet_id, kullanici)
# END bilet_iptal


# BEGIN biletlerim_router
# Prefiks'siz, İKİNCİ bir router - biletler_router'dan (prefix="/biletler")
# AYRI, tek bir rotaya (GET /biletlerim) ev sahipliği yapar.
biletlerim_router = APIRouter(tags=["biletler"])
# END biletlerim_router


# BEGIN biletlerim_liste
@biletlerim_router.get("/biletlerim", response_model=list[Bilet])
def biletlerim_liste(
    kullanici: KullaniciDB = Depends(get_current_user),
    servis: BiletServisi = Depends(get_bilet_servisi),
) -> list[Bilet]:
    """Giriş yapmış kullanıcının YALNIZ KENDİ biletlerini döner - sorgu
    parametresi YOKTUR, kimin biletleri isteniyorsa TOKEN belirler."""
    return servis.kullaniciya_gore_listele(kullanici.id)
# END biletlerim_liste
