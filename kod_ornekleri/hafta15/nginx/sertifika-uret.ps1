# sertifika-uret.ps1 - nginx (PowerShell surumu)
# Hf.12'den tasinan AYNI komut, bu kez cikti nginx/certs/ altina yazilir
# (docker-compose.yml bu klasoru nginx konteynerine salt-okunur baglar).
# YALNIZCA yerel gelistirme/deneme icindir; gercek bir uretim sitesinde
# sertifika guvenilen bir CA'dan (or. Let's Encrypt) alinir.
#
# Calistirma (Windows): powershell -ExecutionPolicy Bypass -File .\nginx\sertifika-uret.ps1
# Calistirma (pwsh)   : pwsh ./nginx/sertifika-uret.ps1
#
# Windows notu: openssl Windows'ta hazir gelmez; Git for Windows ile
# birlikte kurulur (C:\Program Files\Git\mingw64\bin veya usr\bin
# altinda). Betik once PATH'e, sonra Git for Windows'un olagan
# klasorlerine bakar. Git Bash'te -subj "/CN=localhost" bir dosya yolu
# sanilip donusturuldugu icin "//CN=localhost" yazmak gerekir;
# PowerShell'de bu donusum YOKTUR, deger oldugu gibi gecer.
# bash surumundeki "$(dirname "$0")" karsiligi $PSScriptRoot'tur (betigin
# bulundugu klasor); betik hangi klasorden cagrilirsa cagrilsin sertifika
# nginx/certs/ altina yazilir.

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

$CertsDizin = Join-Path $PSScriptRoot "certs"
New-Item -ItemType Directory -Force -Path $CertsDizin | Out-Null

# BEGIN nginx_sertifika_uretimi
& $OpenSsl req -x509 -newkey rsa:2048 -nodes `
    -keyout (Join-Path $CertsDizin "anahtar.pem") `
    -out (Join-Path $CertsDizin "sertifika.pem") `
    -days 365 -subj "/CN=localhost"
# END nginx_sertifika_uretimi

# bash surumundeki "set -e" karsiligi: openssl basarisizsa dur.
if ($LASTEXITCODE -ne 0) {
    Write-Host "HATA: openssl basarisiz oldu (cikis kodu: $LASTEXITCODE)." -ForegroundColor Red
    exit 1
}

Write-Host "Olusturuldu: nginx/certs/anahtar.pem, nginx/certs/sertifika.pem (365 gun gecerli, YALNIZCA yerel deneme icindir)"
exit 0
