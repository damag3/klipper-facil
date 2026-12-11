@echo off
setlocal
title Klipper Facil - Raspberry Pi
echo.
echo  Idioma / Language:  1 = Portugues   2 = English
set /p IDIOMA=  1 / 2 : 
if "%IDIOMA%"=="2" goto en

:pt
set KFL=pt
echo.
echo  Este programa copia o Klipper Facil para o teu Raspberry Pi e instala-o.
echo  O Pi tem de estar ligado, na mesma rede, com o MainsailOS ja a funcionar.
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
for %%I in ("%~dp0.") do set "NOME=%%~nxI"
cd /d "%~dp0.."
echo.
echo  1/2  A copiar os ficheiros. Vai pedir a palavra-passe do Pi.
scp -r "%NOME%" %PIUSER%@%HOST%:~/
if errorlevel 1 goto erropt
echo.
echo  2/2  A instalar no Pi. Vai pedir a palavra-passe outra vez. Pode demorar uns minutos.
ssh -t %PIUSER%@%HOST% "cd ~/%NOME% && KF_LANG=pt bash install.sh"
if errorlevel 1 goto erropt
echo.
echo  Pronto! Abre no browser:  http://%HOST%:8099
pause
exit /b 0
:erropt
echo.
echo  Algo falhou. Confirma o nome/IP do Pi, o utilizador e a palavra-passe, e tenta de novo.
pause
exit /b 1

:en
set KFL=en
echo.
echo  This program copies Klipper Facil to your Raspberry Pi and installs it.
echo  The Pi must be on, on the same network, with MainsailOS already running.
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
for %%I in ("%~dp0.") do set "NOME=%%~nxI"
cd /d "%~dp0.."
echo.
echo  1/2  Copying the files. It will ask for the Pi password.
scp -r "%NOME%" %PIUSER%@%HOST%:~/
if errorlevel 1 goto erroen
echo.
echo  2/2  Installing on the Pi. It will ask for the password again. It can take a few minutes.
ssh -t %PIUSER%@%HOST% "cd ~/%NOME% && KF_LANG=en bash install.sh"
if errorlevel 1 goto erroen
echo.
echo  Done! Open in your browser:  http://%HOST%:8099
pause
exit /b 0
:erroen
echo.
echo  Something failed. Check the Pi name/IP, the user name and the password, and try again.
pause
exit /b 1
