"""Sabit pencere hız sınırlayıcısının `/auth/token` uç noktasını kaba
kuvvete karşı nasıl sınırladığını doğrular.

Her test, `hiz_siniri_deposu`'nu KENDİSİ temizleyerek başlar — bu sözlük
modül düzeyinde (bellekte, tek süreç içinde) tutulur ve başka test
dosyalarının (ör. `test_auth.py`) attığı `/auth/token` istekleriyle
DOLU gelebilir; testin KENDİ 5-istekli senaryosunun DETERMİNİSTİK
kalması için bu temizlik gereklidir.
"""

from app.hiz_siniri import hiz_siniri_deposu


def _yanlis_sifreyle_giris_dene(client):
    return client.post(
        "/auth/token",
        data={"username": "olmayan-kullanici", "password": "yanlis-sifre"},
    )


# BEGIN test_hiz_siniri_asimi_429
def test_hiz_siniri_asimi_429(client):
    hiz_siniri_deposu.clear()

    for _ in range(5):
        cevap = _yanlis_sifreyle_giris_dene(client)
        assert cevap.status_code == 401

    cevap = _yanlis_sifreyle_giris_dene(client)
    assert cevap.status_code == 429
    assert "Retry-After" in cevap.headers
# END test_hiz_siniri_asimi_429


# BEGIN test_hiz_siniri_limit_alti
def test_limit_altinda_hiz_siniri_devreye_girmez(client):
    hiz_siniri_deposu.clear()

    for _ in range(3):
        cevap = _yanlis_sifreyle_giris_dene(client)
        assert cevap.status_code == 401
# END test_hiz_siniri_limit_alti
