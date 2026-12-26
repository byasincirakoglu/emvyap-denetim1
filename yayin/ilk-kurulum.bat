@echo off
rem Siteyi Namecheap'e ilk kez yukler. Bir kez calistirilir.
setlocal
cd /d "%~dp0.."

where git >nul 2>nul || (echo HATA: Git kurulu degil. git-scm.com adresinden kurun. & goto son)
where ssh >nul 2>nul || (echo HATA: Windows OpenSSH istemcisi kurulu degil. & goto son)

set /p KULLANICI=cPanel kullanici adi: 
set /p MAKINE=Sunucu adi (ornek server123.web-hosting.com): 
set SUNUCU=%KULLANICI%@%MAKINE%
set ANAHTAR=%USERPROFILE%\.ssh\id_ed25519

if not exist "%USERPROFILE%\.ssh" mkdir "%USERPROFILE%\.ssh"
if not exist "%ANAHTAR%" ssh-keygen -q -t ed25519 -N "" -f "%ANAHTAR%"

echo.
echo 1/4 Baglanti kuruluyor. "yes/no" sorulursa yes yazin, sonra cPanel sifrenizi girin.
type "%ANAHTAR%.pub" | ssh -p 21098 %SUNUCU% "mkdir -p ~/.ssh && chmod 700 ~/.ssh && tr -d '\r' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys" || goto hata

rem cPanel'in koydugu ornek passenger_wsgi.py bizimkiyle cakismasin diye kaldirilir.
ssh -p 21098 %SUNUCU% "test -d ~/emvyapi || { echo HATA: once cPanel Setup Python App ile emvyapi uygulamasini acin.; exit 1; }; cd ~/emvyapi && { test -d .git || { rm -f passenger_wsgi.py; git init -q && git symbolic-ref HEAD refs/heads/main; }; } && git config receive.denyCurrentBranch updateInstead" || goto hata

echo 2/4 Kod gonderiliyor.
if not exist .git git init -q
git symbolic-ref HEAD refs/heads/main
git config user.name >nul || git config user.name "EMV"
git config user.email >nul || git config user.email "emv@localhost"
git config emv.sunucu %SUNUCU%
git add -A
git diff --cached --quiet || git commit -q -m "Ilk yayin"
git remote remove sunucu >nul 2>nul
git remote add sunucu ssh://%SUNUCU%:21098/~/emvyapi
git push -q sunucu main || goto hata

echo 3/4 Urunler, fotograflar ve ayarlar gonderiliyor.
ssh -p 21098 %SUNUCU% "test -f ~/emvyapi/instance/emv.db"
if errorlevel 1 (
  if exist instance scp -P 21098 -q -r instance %SUNUCU%:emvyapi/ || goto hata
) else (
  echo Sunucuda kayitlar zaten var, uzerine yazilmadi.
)

echo 4/4 Sunucu hazirlaniyor, birkac dakika surebilir.
ssh -p 21098 %SUNUCU% "bash ~/emvyapi/yayin/sunucu-kur.sh" || goto hata
goto son

:hata
echo.
echo HATA: Kurulum yarida kaldi. Yukaridaki yaziyi kopyalayin.
:son
echo.
pause
