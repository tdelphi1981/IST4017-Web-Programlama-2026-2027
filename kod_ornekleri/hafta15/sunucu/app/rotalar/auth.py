"""Kayıt/giriş rotaları - kimlik doğrulamanın (authentication) giriş kapısı."""

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.bagimliliklar import get_kimlik_servisi
from app.hiz_siniri import hiz_sinirlayici
from app.modeller import Kullanici, KullaniciKayit, Token
from app.servisler.kimlik_servisi import KimlikServisi

# BEGIN auth_router
router = APIRouter(prefix="/auth", tags=["auth"])
# END auth_router


# BEGIN auth_kayit
@router.post("/kayit", response_model=Kullanici, status_code=201)
def auth_kayit(
    veri: KullaniciKayit, servis: KimlikServisi = Depends(get_kimlik_servisi)
) -> Kullanici:
    """Şifreyi `bcrypt` ile özetleyip yeni bir `KullaniciDB` satırı eklemek
    ve `kullanici_adi` çakışmasını `409`'a çevirmek artık `KimlikServisi.
    kayit_ol`'un işidir (bkz. ders notu Ünite 1)."""
    return servis.kayit_ol(veri)
# END auth_kayit


# BEGIN token_al
@router.post("/token", response_model=Token, dependencies=[Depends(hiz_sinirlayici)])
def auth_token(
    form_verisi: OAuth2PasswordRequestForm = Depends(),
    servis: KimlikServisi = Depends(get_kimlik_servisi),
) -> Token:
    """`OAuth2PasswordRequestForm`'dan `username`/`password` okur (OAuth2
    standardının alan adları - bizim `kullaniciAdi` alan adımız DEĞİL,
    form-encoded gövde JSON DEĞİL).

    `Depends(hiz_sinirlayici)` bu rotayı kaba kuvvet denemelerine karşı
    sabit pencereli bir sayaçla SINIRLAR (Ünite 3); kimlik doğrulama
    başarısızlığının kendisi (`401`) `KimlikServisi.giris_yap`'in İÇİNDE
    dahi bilinçli olarak bir `HTTPException` olarak KALIR (bkz. "Kapsam ve
    hedefler" kararı - kimlik doğrulama bir alan kuralı değil, HTTP'nin
    kendisine özgü bir kavramdır).
    """
    token = servis.giris_yap(form_verisi.username, form_verisi.password)
    return Token(access_token=token)
# END token_al
