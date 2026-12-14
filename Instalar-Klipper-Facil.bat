@echo off
setlocal
title Klipper Facil - Raspberry Pi
REM ============================================================
REM  Instalador de um so ficheiro / One-file installer
REM  Descobre sozinho a ultima versao (release) do GitHub e instala-a no Pi.
REM  Finds the latest GitHub release by itself and installs it on the Pi.
REM  Edita a linha seguinte UMA vez (utilizador/repositorio do GitHub)
REM  Edit the next line ONCE (GitHub user/repository)
REM ============================================================
set "REPO=damag3/klipper-facil"
set "BASE=https://github.com/%REPO%"

if "%REPO%"=="O_TEU_UTILIZADOR/klipper-facil" (
  echo.
  echo  Este ficheiro ainda nao foi configurado. Abre-o no Bloco de Notas e muda a linha  set "REPO=..."
  echo  This file has not been configured yet. Open it in Notepad and change the  set "REPO=..."  line.
  pause
  exit /b 1
)
echo.
echo  Idioma / Language:  1 = Portugues   2 = English
set /p IDIOMA=  1 / 2 : 
if "%IDIOMA%"=="2" goto en

:pt
echo.
echo  Este programa instala a ultima versao do Klipper Facil no teu Raspberry Pi, descarregando-a do GitHub
echo  diretamente para o Pi. O Pi tem de estar ligado, na mesma rede e com acesso a internet,
echo  com o MainsailOS ja a funcionar.
echo.
where ssh >nul 2>nul
if errorlevel 1 (
  echo  Falta o "Cliente OpenSSH". Abre Definicoes ^> Aplicacoes ^> Funcionalidades opcionais,
  echo  adiciona "Cliente OpenSSH" e volta a abrir este ficheiro.
  pause
  exit /b 1
)
set /p HOST=Nome ou IP do Raspberry Pi (ex.: mainsailos.local): 
set /p PIUSER=Utilizador do Pi (o que definiste no Raspberry Pi Imager): 
echo.
echo  A instalar no Pi. Vai pedir a palavra-passe do Pi. Pode demorar uns minutos.
ssh -t %PIUSER%@%HOST% "cd ~ && T=$(curl -fsSLI -o /dev/null -w '%%{url_effective}' %BASE%/releases/latest | sed 's|.*/||'); case $T in [vV0-9]*) ;; *) T=nenhuma;; esac; (curl -fsSL -o kf.zip %BASE%/releases/download/$T/klipper-facil-pi-$T.zip || curl -fsSL -o kf.zip %BASE%/archive/refs/tags/$T.zip || curl -fsSL -o kf.zip %BASE%/archive/refs/heads/main.zip || curl -fsSL -o kf.zip %BASE%/archive/refs/heads/master.zip) && rm -rf kfx && python3 -m zipfile -e kf.zip kfx && rm -f kf.zip && D=$(ls -d kfx/*/ | head -1) && rm -rf klipper-facil-pi && mv $D klipper-facil-pi && rm -rf kfx && cd klipper-facil-pi && KF_LANG=pt bash install.sh"
if errorlevel 1 goto erropt
echo.
echo  Pronto! Abre no browser:  http://%HOST%:8099
pause
exit /b 0
:erropt
echo.
echo  Algo falhou. Confirma o nome/IP do Pi, o utilizador, a palavra-passe e se o Pi tem internet.
echo  Confirma tambem que o repositorio do GitHub (%REPO%) e publico e que ja tem os ficheiros carregados.
pause
exit /b 1

:en
echo.
echo  This program installs the latest version of Klipper Facil on your Raspberry Pi, downloading it from GitHub
echo  straight onto the Pi. The Pi must be on, on the same network and with internet access,
echo  with MainsailOS already running.
echo.
where ssh >nul 2>nul
if errorlevel 1 (
  echo  "OpenSSH Client" is missing. Open Settings ^> Apps ^> Optional features,
  echo  add "OpenSSH Client" and open this file again.
  pause
  exit /b 1
)
set /p HOST=Raspberry Pi name or IP (e.g. mainsailos.local): 
set /p PIUSER=Pi user name (the one you set in Raspberry Pi Imager): 
echo.
echo  Installing on the Pi. It will ask for the Pi password. It can take a few minutes.
ssh -t %PIUSER%@%HOST% "cd ~ && T=$(curl -fsSLI -o /dev/null -w '%%{url_effective}' %BASE%/releases/latest | sed 's|.*/||'); case $T in [vV0-9]*) ;; *) T=nenhuma;; esac; (curl -fsSL -o kf.zip %BASE%/releases/download/$T/klipper-facil-pi-$T.zip || curl -fsSL -o kf.zip %BASE%/archive/refs/tags/$T.zip || curl -fsSL -o kf.zip %BASE%/archive/refs/heads/main.zip || curl -fsSL -o kf.zip %BASE%/archive/refs/heads/master.zip) && rm -rf kfx && python3 -m zipfile -e kf.zip kfx && rm -f kf.zip && D=$(ls -d kfx/*/ | head -1) && rm -rf klipper-facil-pi && mv $D klipper-facil-pi && rm -rf kfx && cd klipper-facil-pi && KF_LANG=en bash install.sh"
if errorlevel 1 goto erroen
echo.
echo  Done! Open in your browser:  http://%HOST%:8099
pause
exit /b 0
:erroen
echo.
echo  Something failed. Check the Pi name/IP, the user name, the password and that the Pi has internet.
echo  Also check that the GitHub repository (%REPO%) is public and already has the files uploaded.
pause
exit /b 1
