@echo off
rem Draw the ground LA, RW and CV share as one surface, in the viewer caches in C:\Apps\IFCViewer\Caches: for each
rem zone, road pavement first, then LA's, RW's and CV's other ground. The untrimmed caches are kept in
rem C:\Apps\IFCViewer\Untrimmed, and every trim starts from them. regenerate-caches.bat does this at its end;
rem this is for doing it on its own, as after changing what's trimmed.
setlocal
set "OUTPUT=C:\Apps\IFCViewer\Caches"
if not exist "%~dp0cache-logs\" mkdir "%~dp0cache-logs"
for /f %%T in ('powershell.exe -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss"') do set "STAMP=%%T"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "C:\Users\jwmar\Source\IFCFilter\scripts\ground-trim.ps1" -Output "%OUTPUT%" -Log "%~dp0cache-logs\ground-trim-%STAMP%.log"
set "CODE=%ERRORLEVEL%"
echo.
pause
exit /b %CODE%
