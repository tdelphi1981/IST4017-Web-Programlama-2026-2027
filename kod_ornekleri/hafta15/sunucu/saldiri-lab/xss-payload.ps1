# xss-payload.ps1 - (PowerShell surumu)
# Depolanan XSS payload'unun API katmaninda NASIL saklanip dondugunu
# gosterir; bkz. brifler/hafta11-brif.md Unite 2.
#
# DIKKAT (ETIK/HUKUK NOTU): bu betik YALNIZCA ogrencinin KENDI yerel Bilet
# Sistemi'ne karsi, egitim amacli, savunmayi OGRETMEK icin tasarlanmistir;
# baskasina ait, izinsiz bir sisteme karsi bu tekniklerin denenmesi
# HUKUKA AYKIRIDIR.
#
# Calistirma (Windows): powershell -ExecutionPolicy Bypass -File .\saldiri-lab\xss-payload.ps1
# Calistirma (pwsh)   : pwsh ./saldiri-lab/xss-payload.ps1

# Cevaplardaki Turkce harflerin (UTF-8) konsolda dogru gorunmesi icin.
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }

$BaseUrl = "http://127.0.0.1:8000"

# Verilen kullanici icin /auth/token'dan (OAuth2, FORM-ENCODED) bir erisim
# token'i alir; bash surumundeki "curl -s ... | python3 -c json.load(...)"
# karsiligidir. Hata olursa aciklayici bir mesajla betigi durdurur.
function Get-ErisimToken {
    param([string]$Kullanici, [string]$Sifre)
    try {
        $Cevap = Invoke-RestMethod -Method Post -Uri "$BaseUrl/auth/token" `
            -Body @{ username = $Kullanici; password = $Sifre } -ErrorAction Stop
        return $Cevap.access_token
    } catch {
        Write-Host "HATA: '$Kullanici' icin token alinamadi ($($_.Exception.Message)). Sunucu calisiyor ve 'python -m app.tohum' yapildi mi?" -ForegroundColor Red
        exit 1
    }
}

# BEGIN xss_giris_yonetici
$YoneticiToken = Get-ErisimToken -Kullanici "yonetici" -Sifre "yonetici123"
Write-Host "(1) yonetici giris yapti, token alindi."
# END xss_giris_yonetici

# BEGIN xss_payload_etkinlik_olustur
try {
    $null = Invoke-RestMethod -Method Post -Uri "$BaseUrl/etkinlikler" `
        -ContentType "application/json" `
        -Headers @{ Authorization = "Bearer $YoneticiToken" } `
        -Body '{"baslik": "<img src=x onerror=alert(1)>", "tarih": "2026-11-14", "mekan": "Salon A", "kapasite": 50, "biletFiyati": 100}' `
        -ErrorAction Stop
} catch {
    Write-Host "HATA: etkinlik olusturulamadi ($($_.Exception.Message))." -ForegroundColor Red
    exit 1
}
Write-Host "(2) basliginda bir XSS payload'u olan etkinlik olusturuldu."
# END xss_payload_etkinlik_olustur

# BEGIN xss_ham_cevap_goster
Write-Host "(3) GET /etkinlikler ham cevabi:"
# bash surumundeki "python3 -m json.tool" karsiligi: cevap nesneye cevrilip
# girintili JSON olarak yeniden basilir. Windows PowerShell 5.1'in
# ConvertTo-Json'u < > ' & karakterlerini \u003c gibi kacislara cevirdigi
# icin bunlar geri acilir - payload ekranda AYNEN gorunsun.
$Etkinlikler = Invoke-RestMethod -Uri "$BaseUrl/etkinlikler"
(ConvertTo-Json -InputObject $Etkinlikler -Depth 5) `
    -replace '\\u003c', '<' -replace '\\u003e', '>' `
    -replace '\\u0027', "'" -replace '\\u0026', '&'
# NOT: bu ham JSON'u DOGRUDAN bir tarayiciya YAZDIRIRSANIZ tehlikelidir;
# React {baslik} ile YAZINCA otomatik kacislar; bkz. istemci/src/
# bilesenler/EtkinlikKarti.tsx (Hf.4'ten degismedi).
# END xss_ham_cevap_goster
