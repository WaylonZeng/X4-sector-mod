@echo off
rem Extract galaxy/map files from the game for local checks (read only, does not change the game).
rem Usage: extract_maps.bat ["path\to\X4 Foundations"]
rem Or set X4_GAME to the install directory first.
set "GAME=%~1"
if "%GAME%"=="" set "GAME=%X4_GAME%"
if "%GAME%"=="" (
  echo Pass the X4 install directory, or set the X4_GAME environment variable.
  echo Example: extract_maps.bat "C:\Program Files (x86)\Steam\steamapps\common\X4 Foundations"
  pause
  exit /b 1
)
cd /d "%~dp0"
python -X utf8 tools\extract_maps.py "%GAME%"
pause
