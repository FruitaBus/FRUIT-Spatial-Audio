@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
set "ROOTDIR=%CD%"
set "DATAFOLDER="
set "MAPTITLE=TitanDuel 2.2"
set /p "DATAFOLDER=Zero-K data folder containing maps and games or packages (no quotes): "
if not defined DATAFOLDER exit /b 1
set /p "MAPTITLE=Installed map title [TitanDuel 2.2]: "
setlocal EnableDelayedExpansion
set "DATAFOLDER=!DATAFOLDER:"=!"
set "MAPTITLE=!MAPTITLE:"=!"
if not exist "!DATAFOLDER!\." (
 echo Data directory missing
 pause
 exit /b 1
)
set "SPRING_DATADIR=!ROOTDIR!\engine;!DATAFOLDER!"
set "SPRING_ISOLATED=!ROOTDIR!\profile"
set "SPRING_WRITEDIR=!SPRING_ISOLATED!"
if not exist profile mkdir profile
cd profile || exit /b 1
"!ROOTDIR!\engine\spring.exe" --isolation --isolation-dir="!SPRING_ISOLATED!" --write-dir="!SPRING_WRITEDIR!" --config="!SPRING_WRITEDIR!\springsettings.cfg" --game="FRUIT Spatial Audio v0.2.0" --map="!MAPTITLE!"
if errorlevel 1 pause
