"""Rota fonksiyonlarına enjekte edilen bağımlılıklar."""

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.depo.bilet_depo import BiletDeposu
from app.depo.etkinlik_depo import EtkinlikDeposu
from app.depo.koltuk_depo import KoltukDeposu
from app.depo.kullanici_depo import KullaniciDeposu
from app.guvenlik import token_dogrula
from app.orm_modeller import KullaniciDB
from app.servisler.bilet_servisi import BiletServisi
from app.servisler.etkinlik_servisi import EtkinlikServisi
from app.servisler.kimlik_servisi import KimlikServisi
from app.servisler.koltuk_servisi import KoltukServisi
from app.veritabani import get_db
from app.ws.yonetici import yonetici


# BEGIN oauth2_semasi
# tokenUrl, /docs sayfasındaki Authorize butonunun token İSTEYECEĞİ uç
# noktayı belirtir; bu satırın kendisi bir istek ATMAZ, yalnızca /docs'un
# ve OAuth2PasswordBearer'ın Authorization: Bearer başlığını NEREDEN
# beklediğini TANIMLAR.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")
# END oauth2_semasi


# BEGIN get_current_user_bagimliligi
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> KullaniciDB:
    """`Authorization: Bearer <token>` başlığını doğrulayıp o token'a
    karşılık gelen `KullaniciDB` satırını döner.

    Token HİÇ YOKSA `OAuth2PasswordBearer`'ın kendisi zaten 401 fırlatır;
    token VARSA ama imzası/`exp`'i GEÇERSİZSE ya da `sub`'daki kimliğe
    karşılık gelen kullanıcı ARTIK yoksa burada 401 fırlatılır - "SEN
    kimsin, önce kimliğini kanıtla" (Ünite 3).
    """
    kimlik_dogrulama_hatasi = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Kimlik doğrulanamadı",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = token_dogrula(token)
        kullanici_id = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise kimlik_dogrulama_hatasi from None

    kullanici = db.get(KullaniciDB, kullanici_id)
    if kullanici is None:
        raise kimlik_dogrulama_hatasi
    return kullanici
# END get_current_user_bagimliligi


# BEGIN get_current_admin_bagimliligi
def get_current_admin(
    kullanici: KullaniciDB = Depends(get_current_user),
) -> KullaniciDB:
    """`get_current_user`'a DAYANAN ikinci bir zincirleme bağımlılık -
    kullanıcı GEÇERLİ (401 aşaması geçildi) ama rolü `'yonetici'` DEĞİLSE
    403 fırlatır: "SENİ tanıyorum, ama bu işleme iznin yok" (Ünite 3)."""
    if kullanici.rol != "yonetici":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu işlem için yönetici yetkisi gerekir",
        )
    return kullanici
# END get_current_admin_bagimliligi


# BEGIN depo_bagimliliklari
# Her varlık için bir `get_*_depo` fonksiyonu - Hf.8'in `get_depo(db:
# Session = Depends(get_db))` DESENİNİN AYNI kalıpta DÖRT kez genişlemesi;
# her biri bu isteğe ÖZEL bir `Session`'la kurulmuş bir depo nesnesi
# enjekte eder.
def get_etkinlik_depo(db: Session = Depends(get_db)) -> EtkinlikDeposu:
    return EtkinlikDeposu(db)


def get_koltuk_depo(db: Session = Depends(get_db)) -> KoltukDeposu:
    return KoltukDeposu(db)


def get_bilet_depo(db: Session = Depends(get_db)) -> BiletDeposu:
    return BiletDeposu(db)


def get_kullanici_depo(db: Session = Depends(get_db)) -> KullaniciDeposu:
    return KullaniciDeposu(db)
# END depo_bagimliliklari


# BEGIN servis_bagimliliklari
# Her servis için bir `get_*_servisi` fonksiyonu - ilgili depo(lar)ı,
# transaction sınırı için `db`'yi ve gerekiyorsa (KoltukServisi/
# BiletServisi) WS bağlantı yöneticisi tekil örneğini alır. Rota
# fonksiyonlarının `Depends(...)` yazma biçimi Hf.6'dan HİÇ değişmez -
# yalnızca enjekte edilen nesnenin türü değişir ("aynı mekanizma, farklı
# bağımlılık": Hf.6 bellek sözlüğü, Hf.8 VT oturumu, Hf.15 servis nesnesi).
# BEGIN servis_bagimliliklari_etkinlik_koltuk
def get_etkinlik_servisi(
    depo: EtkinlikDeposu = Depends(get_etkinlik_depo),
    db: Session = Depends(get_db),
) -> EtkinlikServisi:
    return EtkinlikServisi(depo, db)


def get_koltuk_servisi(
    depo: KoltukDeposu = Depends(get_koltuk_depo),
    db: Session = Depends(get_db),
) -> KoltukServisi:
    return KoltukServisi(depo, db, yonetici)
# END servis_bagimliliklari_etkinlik_koltuk

# BEGIN servis_bagimliliklari_bilet_kimlik
def get_bilet_servisi(
    bilet_depo: BiletDeposu = Depends(get_bilet_depo),
    koltuk_depo: KoltukDeposu = Depends(get_koltuk_depo),
    db: Session = Depends(get_db),
) -> BiletServisi:
    return BiletServisi(bilet_depo, koltuk_depo, db, yonetici)


def get_kimlik_servisi(
    depo: KullaniciDeposu = Depends(get_kullanici_depo),
    db: Session = Depends(get_db),
) -> KimlikServisi:
    return KimlikServisi(depo, db)
# END servis_bagimliliklari_bilet_kimlik
# END servis_bagimliliklari
