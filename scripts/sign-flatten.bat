@echo off
rem Draw each sign in the GD viewer caches in C:\Apps\IFCViewer\Caches as one face and one grey back plate, so its
rem plate, border and legend don't flicker. regenerate-caches.bat does this at its end for the caches it makes;
rem this is for caches made before. A cache flattened already is left as it is.
setlocal
set "OUTPUT=C:\Apps\IFCViewer\Caches"
if not exist "%~dp0cache-logs\" mkdir "%~dp0cache-logs"
for /f %%T in ('powershell.exe -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss"') do set "STAMP=%%T"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\Users\jwmar\Source\IFCFilter\scripts\sign-flatten.ps1" -Output "%OUTPUT%" -Log "%~dp0cache-logs\sign-flatten-%STAMP%.log"
set "CODE=%ERRORLEVEL%"
echo.
pause
exit /b %CODE%
