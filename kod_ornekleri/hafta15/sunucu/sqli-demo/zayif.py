"""SQL enjeksiyonuna AÇIK, ORM DIŞI bir giriş doğrulama örneği.

DİKKAT: YALNIZCA eğitim amaçlı; bu betik KASITLI olarak GÜVENSİZDİR,
sorguyu f-string ile (STRING BİRLEŞTİRME) oluşturur. `guvenli.py` AYNI
senaryonun parametreli sorguyla yazılmış karşılığıdır (bkz.
brifler/hafta11-brif.md Ünite 4). Bu betik `app/` paketinden BAĞIMSIZDIR,
yalnızca standart kütüphanenin `sqlite3` modülünü kullanır.
"""

import sqlite3


def _veritabani_hazirla() -> sqlite3.Connection:
    """Bellekte geçici bir `kullanicilar` tablosu kurar, TEK bir örnek
    kullanıcı ekler."""
    baglanti = sqlite3.connect(":memory:")
    baglanti.execute("CREATE TABLE kullanicilar (kullanici_adi TEXT, sifre TEXT)")
    baglanti.execute("INSERT INTO kullanicilar VALUES ('aysenur', 'gizli-sifre-1')")
    baglanti.commit()
    return baglanti


# BEGIN zayif_sorgu_olustur
def zayif_sorgu_olustur(kullanici_adi: str, sifre: str) -> str:
    """SQL sorgusunu STRING BİRLEŞTİRME ile (f-string) oluşturur;
    kullanıcı girdisindeki tek tırnak sorgunun SÖZDİZİMSEL YAPISINI
    değiştirebilir."""
    return (
        "SELECT * FROM kullanicilar "
        f"WHERE kullanici_adi = '{kullanici_adi}' AND sifre = '{sifre}'"
    )
# END zayif_sorgu_olustur


# BEGIN zayif_girisi_dogrula
def zayif_girisi_dogrula(kullanici_adi: str, sifre: str) -> bool:
    """Yukarıdaki güvensiz sorguyu ÇALIŞTIRIP en az bir satır dönüp
    dönmediğine göre giriş başarısını belirler."""
    baglanti = _veritabani_hazirla()
    try:
        sorgu = zayif_sorgu_olustur(kullanici_adi, sifre)
        imlec = baglanti.execute(sorgu)
        return imlec.fetchone() is not None
    finally:
        baglanti.close()
# END zayif_girisi_dogrula


# BEGIN zayif_calistir
if __name__ == "__main__":
    payload = "' OR '1'='1' --"
    basarili = zayif_girisi_dogrula(payload, "her-hangi-bir-sey")
    print("GİRİŞ BAŞARILI" if basarili else "GİRİŞ BAŞARISIZ")
# END zayif_calistir
