# sertifika-uret.ps1 - (PowerShell surumu)
# Bu komut, YALNIZCA yerel gelistirme icin kendinden imzali (self-signed)
# bir TLS sertifikasi ve ozel anahtari uretir; bkz. brifler/hafta12-brif.md
# Unite 1. GERCEK bir uretim sitesinde ASLA kullanilmaz - gercek bir
# dagitimda sertifika, guvenilen bir sertifika yetkilisinden (CA, or.
# Let's Encrypt/ACME) alinir (ileri referans: Hf.14, nginx).
#
# Calistirma (Windows): powershell -ExecutionPolicy Bypass -File .\sertifika-uret.ps1
# Calistirma (pwsh)   : pwsh ./sertifika-uret.ps1
#
# Windows notu: openssl Windows'ta hazir gelmez; Git for Windows ile
# birlikte kurulur (C:\Program Files\Git\mingw64\bin veya usr\bin
# altinda). Betik once PATH'e, sonra Git for Windows'un olagan
# klasorlerine bakar. Git Bash'te
# -subj "/CN=localhost" bir dosya yolu sanilip donusturuldugu icin
# "//CN=localhost" yazmak gerekir; PowerShell'de bu donusum YOKTUR, deger
# oldugu gibi gecer.

# openssl programini bulur: once PATH, sonra Git for Windows klasorleri.
function Find-OpenSsl {
    $Komut = Get-Command openssl -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($Komut) { return $Komut.Path }
    $Adaylar = @()
    foreach ($Kok in @($env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:LOCALAPPDATA)) {
        if ($Kok) {
            $Adaylar += Join-Path $Kok "Git\mingw64\bin\openssl.exe"
            $Adaylar += Join-Path $Kok "Git\usr\bin\openssl.exe"
            $Adaylar += Join-Path $Kok "Programs\Git\mingw64\bin\openssl.exe"
            $Adaylar += Join-Path $Kok "Programs\Git\usr\bin\openssl.exe"
        }
    }
    foreach ($Aday in $Adaylar) {
        if (Test-Path $Aday) { return $Aday }
    }
    return $null
}

$OpenSsl = Find-OpenSsl
if (-not $OpenSsl) {
    Write-Host "HATA: 'openssl' bulunamadi. Git for Windows'u kurun (openssl.exe onunla gelir) ya da openssl'i PATH'e ekleyin." -ForegroundColor Red
    exit 1
}

# BEGIN sertifika_uretimi
& $OpenSsl req -x509 -newkey rsa:2048 -nodes `
    -keyout anahtar.pem -out sertifika.pem `
    -days 365 -subj "/CN=localhost"
# END sertifika_uretimi

# bash surumundeki "set -e" karsiligi: openssl basarisizsa dur.
if ($LASTEXITCODE -ne 0) {
    Write-Host "HATA: openssl basarisiz oldu (cikis kodu: $LASTEXITCODE)." -ForegroundColor Red
    exit 1
}

Write-Host "Olusturuldu: anahtar.pem, sertifika.pem (365 gun gecerli, YALNIZCA yerel gelistirme icindir)"
