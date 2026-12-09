
@echo off
setlocal

title Emerald Installer

echo.
echo ================================
echo        EMERALD INSTALLER
echo ================================
echo.

set "SOURCE_DIR=%~dp0"
set "INSTALL_DIR=%LOCALAPPDATA%\emerald"
set "BIN_DIR=%LOCALAPPDATA%\emerald\bin"

echo [1/4] Preparazione installazione...

if exist "%INSTALL_DIR%" (
    rmdir /S /Q "%INSTALL_DIR%"
)

mkdir "%INSTALL_DIR%"
mkdir "%BIN_DIR%"

echo [2/4] Copia dei file...

robocopy "%SOURCE_DIR%" "%INSTALL_DIR%" /E /XD "%INSTALL_DIR%" /XF install.bat install.sh

if errorlevel 8 (
    echo ERRORE durante la copia!
    pause
    exit /b 1
)

echo [3/4] Creazione launcher...

if not exist "%INSTALL_DIR%\emerald\emerald.exe" (
    echo ERRORE: eseguibile Emerald non trovato!
    pause
    exit /b 1
)

(
    echo @echo off
    echo "%INSTALL_DIR%\emerald\emerald.exe" %%*
) > "%BIN_DIR%\emerald.bat"

echo Configurazione PATH...

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
 "$p = [Environment]::GetEnvironmentVariable('Path', 'User');" ^
 "$d = '%BIN_DIR%';" ^
 "$parts = @($p -split ';' | Where-Object { $_ });" ^
 "if (-not ($parts | Where-Object { $_.TrimEnd('\') -ieq $d.TrimEnd('\') })) {" ^
 " [Environment]::SetEnvironmentVariable('Path', (@($parts) + $d) -join ';', 'User')" ^
 "}"

if errorlevel 1 (
    echo Errore durante la configurazione PATH!
    pause
    exit /b 1
)

echo.
echo ================================
echo    INSTALLAZIONE COMPLETATA!
echo ================================
echo.
echo Emerald installato in:
echo %INSTALL_DIR%
echo.
echo Riavvia il terminale.
echo Digita emerald per avviare il programma.
echo.

pause
