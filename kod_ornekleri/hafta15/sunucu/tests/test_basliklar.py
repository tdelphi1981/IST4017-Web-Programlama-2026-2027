"""`GuvenlikBasliklariMiddleware`'in altı güvenlik başlığını HER cevaba
eklediğini doğrular."""


# BEGIN test_guvenlik_basliklari_var
def test_tum_guvenlik_basliklari_var(client):
    cevap = client.get("/etkinlikler")
    assert cevap.status_code == 200
    basliklar = cevap.headers
    assert basliklar["content-security-policy"] == (
        "default-src 'self'; script-src 'self'; frame-ancestors 'none'"
    )
    assert basliklar["x-content-type-options"] == "nosniff"
    assert basliklar["x-frame-options"] == "DENY"
    assert basliklar["referrer-policy"] == "strict-origin-when-cross-origin"
    assert basliklar["permissions-policy"] == (
        "geolocation=(), camera=(), microphone=()"
    )
    assert basliklar["strict-transport-security"] == "max-age=31536000"
# END test_guvenlik_basliklari_var
