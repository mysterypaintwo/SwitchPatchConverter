
@echo off
title Atmosphere to kaiHEN IPS Converter

cd /d "%~dp0"

echo =======================================================
echo       Atmosphere Cheats to kaiHEN IPS Converter
echo =======================================================
echo.

where python >nul 2>&1

if %errorlevel%==0 (
    python build_patches.py
    goto END
)

where py >nul 2>&1

if %errorlevel%==0 (
    py -3 build_patches.py
    goto END
)

echo ERROR: Python 3 was not found.
echo.
echo Please install Python 3 and enable:
echo "Add Python to PATH"
echo.
echo Download: https://www.python.org/downloads/

:END
echo.
pause
