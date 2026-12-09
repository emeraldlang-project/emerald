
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

echo [1/3] Preparazione installazione...

if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

echo [2/3] Copia dei file...

robocopy "%SOURCE_DIR%" "%INSTALL_DIR%" /E /XF install.bat

if errorlevel 8 (
    echo.
    echo ERRORE durante la copia dei file!
    pause
    exit /b 1
)

echo.
echo [3/3] Configurazione PATH...

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
 "$p = [Environment]::GetEnvironmentVariable('Path', 'User');" ^
 "$d = '%INSTALL_DIR%';" ^
 "$parts = @($p -split ';' | Where-Object { $_ });" ^
 "if (-not ($parts | Where-Object { $_.TrimEnd('\') -ieq $d.TrimEnd('\') })) {" ^
 "  $new = (@($parts) + $d) -join ';';" ^
 "  [Environment]::SetEnvironmentVariable('Path', $new, 'User');" ^
 "}"

if errorlevel 1 (
    echo Errore durante la configurazione del PATH.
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
echo Riavvia il terminale per utilizzare Emerald.
echo.
echo Digita emerald per iniziare!
echo.

pause
