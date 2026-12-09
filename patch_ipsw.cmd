@echo off
setlocal
rem Drag and drop your .ipsw onto this file (Windows).
rem It creates <name>_mod.ipsw next to it with MinimumSystemPartition +1387 (Upgrade identity only).
chcp 65001 >nul
if "%~1"=="" (
  echo Drag your .ipsw file onto this .cmd file.
  echo فایل ipsw را روی همین فایل بکش و رها کن.
  pause & exit /b 1
)
where py >nul 2>nul && (set PY=py -3) || (set PY=python)
%PY% --version >nul 2>nul || (
  echo Python 3 is not installed. Install it from python.org and tick "Add python.exe to PATH".
  echo Python نصب نیست. از python.org نصب کن و تیک Add python.exe to PATH را بزن.
  pause & exit /b 1
)
%PY% "%~dp0patch_msp.py" show "%~1" || (pause & exit /b 1)
echo.
%PY% "%~dp0patch_msp.py" patch "%~1" --add 1387
echo.
pause
