"""`GET /etkinlikler` sayfalama zarfının alanlarını doğrular.

Hf.8'in `test_etkinlik_sayfalama`sının YERİNİ ALIR - Hf.8'den beri
`?sayfa=&boyut=` parametreleri VARDI, ama istemci kaç toplam kayıt
OLDUĞUNU/bir SONRAKİ sayfa VAR MI hiç BİLEMİYORDU; bu dosya artık TAM
zarfı (`ogeler`/`toplam`/`sayfa`/`boyut`/`sonrakiSayfa`) doğrular.
"""


def _yetkili_baslik(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _uc_etkinlik_olustur(client, yonetici_token):
    for sira in range(3):
        client.post(
            "/etkinlikler",
            json={
                "baslik": f"Etkinlik {sira}",
                "tarih": "2026-11-14",
                "mekan": "Salon A",
                "kapasite": 100,
                "biletFiyati": 250,
            },
            headers=_yetkili_baslik(yonetici_token),
        )


# BEGIN test_sayfalama_zarfi
def test_sayfalama_zarfi_alanlari(client, yonetici_token):
    _uc_etkinlik_olustur(client, yonetici_token)

    cevap = client.get("/etkinlikler")
    assert cevap.status_code == 200
    zarf = cevap.json()

    assert set(zarf.keys()) == {"ogeler", "toplam", "sayfa", "boyut", "sonrakiSayfa"}
    assert isinstance(zarf["ogeler"], list)
    assert zarf["toplam"] == 3
    assert zarf["sayfa"] == 1
    assert zarf["boyut"] == 20
    assert zarf["sonrakiSayfa"] is False
# END test_sayfalama_zarfi


# BEGIN test_sayfalama_boyut
def test_sayfalama_boyut_siniri(client, yonetici_token):
    _uc_etkinlik_olustur(client, yonetici_token)

    ilk_sayfa = client.get("/etkinlikler", params={"sayfa": 1, "boyut": 2})
    assert ilk_sayfa.status_code == 200
    zarf = ilk_sayfa.json()
    assert len(zarf["ogeler"]) == 2
    assert zarf["toplam"] == 3

    ikinci_sayfa = client.get("/etkinlikler", params={"sayfa": 2, "boyut": 2})
    assert len(ikinci_sayfa.json()["ogeler"]) == 1
# END test_sayfalama_boyut


# BEGIN test_sonraki_sayfa
def test_sonraki_sayfa_dogru_hesaplanir(client, yonetici_token):
    _uc_etkinlik_olustur(client, yonetici_token)

    ilk_sayfa = client.get("/etkinlikler", params={"sayfa": 1, "boyut": 2}).json()
    assert ilk_sayfa["sonrakiSayfa"] is True  # 1 * 2 = 2 < 3 (toplam)

    ikinci_sayfa = client.get("/etkinlikler", params={"sayfa": 2, "boyut": 2}).json()
    assert ikinci_sayfa["sonrakiSayfa"] is False  # 2 * 2 = 4 >= 3 (toplam)
# END test_sonraki_sayfa
