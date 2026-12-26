@echo off
rem Son yayinlanan degisikligi geri alir.
cd /d "%~dp0"
echo Son yayinlanan degisiklik geri alinacak:
git log -1 --format="%%cd" --date=format:"%%d.%%m.%%Y %%H:%%M"
set /p CEVAP=Emin misiniz? (e/h): 
if /i not "%CEVAP%"=="e" goto son
git add -A
git diff --cached --quiet || (echo HATA: Yayinlanmamis degisiklik var. Once yayinla.bat calistirin. & git reset -q & goto son)
git revert --no-edit HEAD >nul || (echo HATA: Geri alinamadi. & git revert --abort & goto son)
git push -q sunucu main
:son
echo.
pause
