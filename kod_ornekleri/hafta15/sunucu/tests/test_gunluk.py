"""İstek kimliği (request id) + yapılandırılmış günlüklemeyi doğrular."""

import logging


# BEGIN test_istek_id_basligi_var
def test_istek_id_basligi_var(client):
    cevap = client.get("/etkinlikler")
    assert cevap.status_code == 200
    assert "X-Request-Id" in cevap.headers
    assert len(cevap.headers["X-Request-Id"]) > 0
# END test_istek_id_basligi_var


# BEGIN test_log_hassas_veri_icermez
def test_log_hassas_veri_icermez(client, caplog):
    """Yanlış bir şifreyle giriş denemesi log satırları ÜRETİR, ama bu
    satırların HİÇBİRİNDE şifrenin/kullanıcı adının metni GEÇMEZ."""
    with caplog.at_level(logging.INFO, logger="bilet_sistemi"):
        cevap = client.post(
            "/auth/token",
            data={"username": "musteri1", "password": "cok-gizli-sifrem"},
        )
    assert cevap.status_code == 401

    tum_alan_degerleri = "\n".join(
        f"{kayit.getMessage()} {kayit.__dict__}" for kayit in caplog.records
    )
    assert "cok-gizli-sifrem" not in tum_alan_degerleri
    assert "musteri1" not in tum_alan_degerleri

    guvenlik_olaylari = [
        kayit for kayit in caplog.records if getattr(kayit, "event", None) == "guvenlik_olayi"
    ]
    assert len(guvenlik_olaylari) >= 1
# END test_log_hassas_veri_icermez
