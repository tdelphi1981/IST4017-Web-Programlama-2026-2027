"""N+1 sorununun bir toplama sorgusuyla çözüldüğünü, `SELECT` sorgu
sayısının etkinlik sayısından BAĞIMSIZ, sabit kaldığını doğrular.

5 VE 50 etkinlikli İKİ AYRI test veritabanında `GET /etkinlikler` çağrılır;
`event.listens_for(engine, "before_cursor_execute")` kancasıyla kurulan
sayaç, İKİ durumda da AYNI `SELECT` sayısını (2 - satırlar + toplam)
görmelidir. Sayaç yalnızca `SELECT` cümlelerini sayar; `sqlite_yazma_
kilidi_uygula`'nın her transaction başında gönderdiği `BEGIN IMMEDIATE`
pragma'sı N+1 tartışmasıyla ilgisizdir, sayıma dahil edilmez.
"""

from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.guvenlik import sifre_ozetle, token_uret
from app.main import app
from app.orm_modeller import EtkinlikDB, KoltukDB, KullaniciDB
from app.veritabani import Base, get_db, sqlite_yazma_kilidi_uygula


def _yetkili_baslik(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


# BEGIN sorgu_sayaci_fixture
def _etkinlikli_istemci_kur(etkinlik_sayisi: int):
    """`etkinlik_sayisi` kadar etkinlik (her biri iki koltukla) tohumlanmış,
    izole bir `TestClient` VE bu istemcinin çalıştırdığı `SELECT`
    cümlelerini sayan bir liste döner."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    sqlite_yazma_kilidi_uygula(engine)
    Base.metadata.create_all(engine)
    session_fabrikasi = sessionmaker(bind=engine)

    select_sorgulari: list[str] = []

    @event.listens_for(engine, "before_cursor_execute")
    def _sorgu_say(_conn, _cursor, statement, _params, _context, _executemany):
        if statement.strip().upper().startswith("SELECT"):
            select_sorgulari.append(statement)

    db = session_fabrikasi()
    simdi = datetime.now().isoformat()
    yonetici = KullaniciDB(
        kullanici_adi="yonetici",
        eposta="yonetici@ktu.edu.tr",
        sifre_ozeti=sifre_ozetle("yonetici123"),
        rol="yonetici",
        olusturma_zamani=simdi,
    )
    db.add(yonetici)
    for i in range(etkinlik_sayisi):
        etkinlik = EtkinlikDB(
            baslik=f"Etkinlik {i}",
            tarih="2026-11-14",
            mekan="Salon A",
            kapasite=10,
            bilet_fiyati=100,
        )
        db.add(etkinlik)
        db.flush()
        db.add(KoltukDB(etkinlik_id=etkinlik.id, sira=1, koltuk_no=1, durum="bos"))
        db.add(KoltukDB(etkinlik_id=etkinlik.id, sira=1, koltuk_no=2, durum="bos"))
    db.commit()
    db.refresh(yonetici)
    token = token_uret(yonetici)
    db.close()

    def get_db_gecersiz_kil():
        oturum = session_fabrikasi()
        try:
            yield oturum
        finally:
            oturum.close()

    app.dependency_overrides[get_db] = get_db_gecersiz_kil
    istemci = TestClient(app)
    select_sorgulari.clear()  # kurulum sorguları sayıma dahil edilmez
    return istemci, select_sorgulari, token
# END sorgu_sayaci_fixture


# BEGIN test_n1_sabit_sorgu_sayisi
def test_n1_sabit_sorgu_sayisi():
    # BEGIN test_n1_sabit_sorgu_sayisi_5
    try:
        istemci_5, sorgular_5, token_5 = _etkinlikli_istemci_kur(5)
        cevap_5 = istemci_5.get(
            "/etkinlikler", params={"boyut": 100}, headers=_yetkili_baslik(token_5)
        )
        assert cevap_5.status_code == 200
        assert len(cevap_5.json()["ogeler"]) == 5
        sorgu_sayisi_5 = len(sorgular_5)
    finally:
        app.dependency_overrides.pop(get_db, None)
    # END test_n1_sabit_sorgu_sayisi_5

    # BEGIN test_n1_sabit_sorgu_sayisi_50
    try:
        istemci_50, sorgular_50, token_50 = _etkinlikli_istemci_kur(50)
        cevap_50 = istemci_50.get(
            "/etkinlikler", params={"boyut": 100}, headers=_yetkili_baslik(token_50)
        )
        assert cevap_50.status_code == 200
        assert len(cevap_50.json()["ogeler"]) == 50
        sorgu_sayisi_50 = len(sorgular_50)
    finally:
        app.dependency_overrides.pop(get_db, None)

    # Etkinlik sayısı 5'ten 50'ye çıkar (10 KAT artar), ama SELECT sayısı
    # AYNI kalır - toplama sorgusu N+1'i N'den BAĞIMSIZ, sabit 2 sorguya
    # (sayfa satırları + toplam sayım) indirger.
    assert sorgu_sayisi_5 == sorgu_sayisi_50 == 2
    # END test_n1_sabit_sorgu_sayisi_50
# END test_n1_sabit_sorgu_sayisi
