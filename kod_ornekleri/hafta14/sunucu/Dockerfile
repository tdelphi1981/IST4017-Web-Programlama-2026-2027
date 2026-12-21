# BEGIN taban_imaj
# slim varyanti tam python imajindan cok daha kucuktur; Hf.6'nin Python
# 3.12 karariyla tutarlidir.
FROM python:3.12-slim
WORKDIR /uygulama
# END taban_imaj

# BEGIN root_olmayan_kullanici
# root olmayan bir kullanici, konteyner icinde bir guvenlik acigi istismar
# edilse bile saldirganin root yetkisiyle calismasini engeller. SQLite bir
# yazma isleminde /uygulama dizinine de (gecici bir gunluk/wal dosyasi
# icin) yazabilmelidir; WORKDIR bu yuzden uygulamaci'ye sahiplendirilir.
RUN useradd --create-home --shell /bin/bash uygulamaci \
    && chown uygulamaci:uygulamaci /uygulama
# END root_olmayan_kullanici

# BEGIN bagimlilik_katmani
# Bagimlilik kurulumu uygulama kodundan ONCE kopyalanir: yalnizca bu dosya
# degistiginde bu katman yeniden insa edilir, kod degistiginde Docker bu
# katmani onbellekten kullanir (dakikalar surebilen bir pip install
# yeniden calismaz).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# END bagimlilik_katmani

# BEGIN uygulama_kopyala
COPY --chown=uygulamaci:uygulamaci app/ app/
# END uygulama_kopyala

# BEGIN veri_dizinleri_hazirla
# Docker Engine 29'da bir adlandirilmis hacmi tek bir DOSYA hedefine
# baglamak "source is not directory" hatasi verir (yalnizca bir DIZIN
# hedefi imaj icerigini hacme kopyalayabilir); bu yuzden veri/ ve
# bildirimler/ birer dizin olarak onceden olusturulup sahiplendirilir -
# hacim ilk baglandiginda bos degil, root olmayan kullanici tarafindan
# yazilabilir bir dizin olarak baslar. Gercek bilet.db dosyasinin yolu
# VERITABANI_YOLU ortam degiskeniyle verilir (bkz. docker-compose.yml).
RUN mkdir -p veri bildirimler \
    && chown uygulamaci:uygulamaci veri bildirimler
# END veri_dizinleri_hazirla

# BEGIN calistirma_komutu
USER uygulamaci
EXPOSE 8000
# dikkat: --reload YOKTUR - uretim imaji her zaman reload'suz calisir;
# --ssl-* bayraklari da YOKTUR, TLS sonlandirma nginx'te olur (Unite 3).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
# END calistirma_komutu
