# idor.ps1 - (PowerShell surumu)
# IDOR (Insecure Direct Object Reference) saldiri denemesi; bkz.
# brifler/hafta11-brif.md Unite 1.
#
# DIKKAT (ETIK/HUKUK NOTU): bu betik YALNIZCA ogrencinin KENDI yerel Bilet
# Sistemi'ne karsi, egitim amacli, savunmayi OGRETMEK icin tasarlanmistir;
# baskasina ait, izinsiz bir sisteme karsi bu tekniklerin denenmesi
# HUKUKA AYKIRIDIR.
#
# Once sunucuyu baslatip ornek verileri yukleyin:
#   uvicorn app.main:app --reload
#   python -m app.tohum
# ardindan: powershell -ExecutionPolicy Bypass -File .\saldiri-lab\idor.ps1
# (pwsh ile: pwsh ./saldiri-lab/idor.ps1)

# Windows'ta curl.exe, macOS/Linux'ta (pwsh) curl programi kullanilir
# ("curl" adi Windows PowerShell 5.1'de Invoke-WebRequest'in takma adidir).
$Curl = Get-Command curl.exe -CommandType Application -ErrorAction SilentlyContinue |
    Select-Object -First 1
if (-not $Curl) {
    $Curl = Get-Command curl -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
}
if (-not $Curl) {
    Write-Host "HATA: 'curl.exe' bulunamadi (Windows 10 1803+ ile hazir gelir)." -ForegroundColor Red
    exit 1
}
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

# BEGIN idor_giris_musteri1
$Musteri1Token = Get-ErisimToken -Kullanici "musteri1" -Sifre "musteri123"
Write-Host "(1) musteri1 giris yapti, token alindi."
# END idor_giris_musteri1

# BEGIN idor_bilet_satin_al
try {
    $Koltuklar = Invoke-RestMethod -Uri "$BaseUrl/etkinlikler/1/koltuklar" -ErrorAction Stop
    $KoltukId = ($Koltuklar | Where-Object { $_.durum -eq "bos" } | Select-Object -First 1).id
    $Bilet = Invoke-RestMethod -Method Post -Uri "$BaseUrl/biletler" `
        -ContentType "application/json" `
        -Headers @{ Authorization = "Bearer $Musteri1Token" } `
        -Body "{""koltukId"": $KoltukId}" -ErrorAction Stop
    $BiletId = $Bilet.id
} catch {
    Write-Host "HATA: musteri1 bilet satin alamadi ($($_.Exception.Message))." -ForegroundColor Red
    exit 1
}
Write-Host "(2) musteri1 bilet satin aldi: bilet id = $BiletId"
# END idor_bilet_satin_al

# BEGIN idor_saldirgan_kayit_giris
# Kayit cevabi (bash'teki > /dev/null gibi) yok sayilir; hesap zaten varsa
# donen 409 da sessizce gecilir.
try {
    $null = Invoke-RestMethod -Method Post -Uri "$BaseUrl/auth/kayit" `
        -ContentType "application/json" `
        -Body '{"kullaniciAdi": "saldirgan", "eposta": "saldirgan@ktu.edu.tr", "sifre": "saldirgan-sifre"}' `
        -ErrorAction Stop
} catch { }
$SaldirganToken = Get-ErisimToken -Kullanici "saldirgan" -Sifre "saldirgan-sifre"
Write-Host "(3) yeni bir 'saldirgan' hesabi acildi, giris yapildi."
# END idor_saldirgan_kayit_giris

# BEGIN idor_saldiri_denemesi
Write-Host "(4) saldirgan, musteri1'in bileti (id=$BiletId) uzerinde GET deniyor:"
& $Curl -sS -i "$BaseUrl/biletler/$BiletId" -H "Authorization: Bearer $SaldirganToken"
# Beklenen: 403 Forbidden, govdede bilet DETAYI (koltukId/kullaniciId/
# satinAlmaZamani) YOKTUR; sahiplik kontrolu IDOR saldirisini ENGELLER.
# END idor_saldiri_denemesi
