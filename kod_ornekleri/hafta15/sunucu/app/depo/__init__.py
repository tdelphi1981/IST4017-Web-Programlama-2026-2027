"""Depo katmani - yalnizca veritabani sorgusu/ekleme/guncelleme/silme yapan,
is kurali tasimayan siniflar.

Hf.8'den Hf.14'e kadar buyuyen tek `Depo` sinifi (dort varligin TUM CRUD
metotlarini tek bir sinifta toplayan bir "Tanri sinifi") bu hafta dort kucuk,
tek sorumluluklu sinifa ayrisir - her biri yalnizca kendi varliginin
sorgularini tasir, hicbiri `db.commit()` cagirmaz (transaction siniri
`app/servisler/*.py`'dedir).
"""

# BEGIN depo_paketi_disa_aktarim
from app.depo.bilet_depo import BiletDeposu
from app.depo.etkinlik_depo import EtkinlikDeposu
from app.depo.koltuk_depo import KoltukDeposu
from app.depo.kullanici_depo import KullaniciDeposu

__all__ = ["BiletDeposu", "EtkinlikDeposu", "KoltukDeposu", "KullaniciDeposu"]
# END depo_paketi_disa_aktarim
