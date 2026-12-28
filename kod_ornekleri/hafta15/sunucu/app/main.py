"""Uygulama giriş noktası - FastAPI nesnesini oluşturur, router'ları bağlar."""

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app import orm_modeller  # noqa: F401  (ORM modellerinin Base'e KAYDI için)
from app.ayarlar import get_ayarlar
from app.govde_siniri import GovdeSiniriMiddleware
from app.gunluk import IstekGunlukMiddleware
from app.guvenlik_basliklari import GuvenlikBasliklariMiddleware
from app.hata_isleyici import (
    alan_hatasi_isleyici,
    dogrulama_hatasi_isleyici,
    genel_500_isleyici,
    http_hatasi_isleyici,
)
from app.hatalar import AlanHatasi
from app.rotalar import auth, biletler, etkinlikler, koltuklar
from app.veritabani import Base, engine
from app.ws.rotalar import ws_router

# BEGIN uygulama_olustur
app = FastAPI(
    title="KTÜ Etkinlik ve Bilet Sistemi API",
    version="0.1.0",
)
# END uygulama_olustur


# BEGIN tablo_olustur
# Uygulama BAŞLARKEN, henüz YOKSA, tüm ORM modellerinin (EtkinlikDB,
# KoltukDB, BiletDB) tablolarını bilet.db dosyasında oluşturur. Bu çağrı
# MEVCUT bir tabloyu ASLA GÜNCELLEMEZ - bir sütun eklerseniz create_all
# bunu MEVCUT tabloya yansıtmaz (dikkat: gerçek bir projede şema
# değişiklikleri Alembic gibi bir göç [migration] aracıyla sürüm sürüm
# kaydedilir; bu ders bu aracı KULLANMAZ, yalnızca ADINI anar).
Base.metadata.create_all(engine)
# END tablo_olustur


# BEGIN cors_ayari
# Tarayıcı, Vite geliştirme sunucusunun (http://localhost:5173) origin'inden
# bu API'nin (8000) origin'ine fetch attığında varsayılan olarak cevabı JS
# koduna okutturmaz (aynı-origin politikası). CORSMiddleware, sunucunun
# cevaplarına "bu cevabı şu origin'ler okuyabilir" başlığını (ve
# gerektiğinde preflight OPTIONS cevabını) ekler. allow_origins ARTIK
# `.env`'deki ayarlar.cors_origins'ten okunur (Hf.7'den beri kod İÇİNDE
# SABİT duran liste kalkar) - "*" (herkese izin) üretim ortamında güvenlik
# riski taşır (ayrıntı Hf.11), bu yüzden yalnızca AÇIKÇA izin verilen
# adresler eklenir. Starlette'te SON eklenen middleware çalışma zamanında
# EN DIŞTADIR; bu middleware İLK eklenir, yani EN İÇTE (router'a en yakın)
# kalır (middleware sırasının tam gerekçesi aşağıdaki üç bağlamada).
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_ayarlar().cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# END cors_ayari


# BEGIN guvenlik_basliklari_baglama
# CORS'tan DAHA DIŞTA eklenir: bu sayede güvenlik başlıkları yalnızca
# BAŞARILI CORS isteklerine değil, TÜM cevaplara (CORS reddi dahil)
# uygulanır.
app.add_middleware(GuvenlikBasliklariMiddleware)
# END guvenlik_basliklari_baglama


# BEGIN govde_siniri_baglama
# GuvenlikBasliklari'ndan DAHA DIŞTA eklenir: aşırı büyük bir gövde mümkün
# olduğunca erken (gövde henüz okunmadan) reddedilmelidir; bu sıralama, o
# reddin (413 cevabı) de GuvenlikBasliklari katmanından geçerek güvenlik
# başlıklarını almasını sağlar.
app.add_middleware(GovdeSiniriMiddleware)
# END govde_siniri_baglama


# BEGIN gunluk_middleware_baglama
# SON eklenir; Starlette'te SON eklenen middleware çalışma zamanında EN
# DIŞTADIR - böylece hangi sebeple reddedilirse reddedilsin (gövde çok
# büyük, hız sınırı aşıldı, CORS reddi, normal bir hata) HER istek bir
# istek kimliği alır ve günlüğe yazılır; bu katman dışarıdaysa hiçbir
# istek "kayıt dışı" kalmaz.
app.add_middleware(IstekGunlukMiddleware)
# END gunluk_middleware_baglama


# BEGIN hata_isleyicileri_baglama
# Hf.15: dört işleyici, dördü de AYNI zarfı ({"hata": {...}}) üretir (bkz.
# app/hata_isleyici.py, ders notu Ünite 3) - SIRA ÖNEMLİ DEĞİLDİR,
# Starlette bir istisnanın sınıf hiyerarşisinde EN ÖZEL eşleşen işleyiciyi
# seçer: RequestValidationError (422, Pydantic/istek gövdesi doğrulaması),
# AlanHatasi (404/409/403, Ünite 1'in servis katmanından fırlayan alan
# hataları), HTTPException (401/403/404/409/429, FastAPI'nin KENDİ
# varsayılan işleyicisinin YERİNİ alır - `Depends(get_current_user)`/
# `hiz_sinirlayici`'nin fırlattığı istisnalar dahil), Exception (500,
# hiçbir yerde yakalanmamış BEKLENMEYEN istisnalar; ham Traceback ASLA
# sızmaz). Bu kayıt middleware yığınından BAĞIMSIZ, ayrı bir mekanizmadır
# (istisna işleme); ürettiği cevap yine de yukarıdaki middleware
# katmanlarından geçerek (GuvenlikBasliklari ve İstekGunluk dahil)
# istemciye ulaşır.
app.add_exception_handler(RequestValidationError, dogrulama_hatasi_isleyici)
app.add_exception_handler(AlanHatasi, alan_hatasi_isleyici)
app.add_exception_handler(HTTPException, http_hatasi_isleyici)
app.add_exception_handler(Exception, genel_500_isleyici)
# END hata_isleyicileri_baglama


# BEGIN kok_rota
@app.get("/")
def kok_rota() -> dict[str, str]:
    return {"mesaj": "KTÜ Etkinlik ve Bilet Sistemi API'sine hoş geldiniz"}
# END kok_rota


# BEGIN router_baglama
app.include_router(auth.router)
app.include_router(etkinlikler.router)
app.include_router(koltuklar.router)
app.include_router(biletler.router)
app.include_router(biletler.biletlerim_router)
# END router_baglama


# BEGIN websocket_router_baglama
# `@app.websocket(...)` normal `@app.get`/`@app.post`'tan farklı bir
# dekoratördür, ama router'a BAĞLANMASI aynı `include_router` mekanizmasıyla
# olur; middleware yığını (CORS/GuvenlikBasliklari/GovdeSiniri/İstekGunluk)
# WebSocket el sıkışma isteğine de UYGULANIR.
app.include_router(ws_router)
# END websocket_router_baglama
