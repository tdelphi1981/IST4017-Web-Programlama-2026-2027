"""Arka plan bildirim görevi (`app/bildirim.py`) için testler."""

import app.rotalar.biletler as biletler_modulu


def _yetkili_baslik(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


# BEGIN test_bilet_olusturma_arka_plan_bildirim
def test_bilet_olusturma_arka_plan_bildirim(
    client, yonetici_token, musteri_token, tmp_path, monkeypatch
):
    """`POST /biletler`'in tetiklediği `background_tasks.add_task(...)`
    çağrısını, `bildirim_klasoru`'nü İZOLE bir `tmp_path` klasörüne
    yönlendirerek doğrular.

    `TestClient` (Starlette) `BackgroundTasks`'ı, cevap ÜRETİLDİKTEN sonra
    ama TEST fonksiyonu hâlâ çalışırken (senkron biçimde) çalıştırır; bu
    YÜZDEN dosyanın varlığı `client.post(...)` çağrısı DÖNDÜKTEN hemen
    sonra kontrol edilebilir; kullanıcı ise `curl -w '%{time_total}s'` ile
    ölçüldüğünde bu 2 saniyelik gecikmeyi HİÇ BEKLEMEZ (bkz. README).
    """

    # BEGIN test_bildirim_izolasyon
    class _GeciciAyarlar:
        bildirim_klasoru = str(tmp_path)

    monkeypatch.setattr(biletler_modulu, "get_ayarlar", lambda: _GeciciAyarlar())
    # END test_bildirim_izolasyon

    etkinlik = client.post(
        "/etkinlikler",
        json={
            "baslik": "Konser",
            "tarih": "2026-11-14",
            "mekan": "Salon A",
            "kapasite": 100,
            "biletFiyati": 250,
        },
        headers=_yetkili_baslik(yonetici_token),
    ).json()
    koltuk = client.post(
        f"/etkinlikler/{etkinlik['id']}/koltuklar",
        json={"sira": 1, "koltukNo": 5},
        headers=_yetkili_baslik(yonetici_token),
    ).json()

    # BEGIN test_bildirim_dogrulama
    cevap = client.post(
        "/biletler",
        json={"koltukId": koltuk["id"]},
        headers=_yetkili_baslik(musteri_token),
    )
    assert cevap.status_code == 201
    bilet_id = cevap.json()["id"]

    dosya_yolu = tmp_path / f"bilet-{bilet_id}.txt"
    assert dosya_yolu.exists()
    assert f"Bilet #{bilet_id}" in dosya_yolu.read_text(encoding="utf-8")
    # END test_bildirim_dogrulama
# END test_bilet_olusturma_arka_plan_bildirim
