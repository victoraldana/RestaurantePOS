@echo off
echo ========================================
echo   COMPILADOR TURINPOS - WINDOWS
echo ========================================
echo.

REM Verificar que estamos en el entorno correcto
echo [1/5] Verificando entorno...
if not exist "app.py" (
    echo ERROR: No se encuentra app.py
    echo Asegurate de ejecutar este script en la carpeta del proyecto
    pause
    exit /b 1
)

REM Detectar ruta de CustomTkinter automaticamente
echo.
echo [2/5] Detectando ruta de CustomTkinter...
python -c "import customtkinter; import os; print(os.path.dirname(customtkinter.__file__))" > temp_path.txt
set /p CTK_PATH=<temp_path.txt
del temp_path.txt

if "%CTK_PATH%"=="" (
    echo ERROR: No se pudo detectar CustomTkinter
    echo Instalalo con: pip install customtkinter
    pause
    exit /b 1
)

echo CustomTkinter encontrado en: %CTK_PATH%

REM Limpiar compilaciones anteriores
echo.
echo [3/5] Limpiando compilaciones anteriores...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
echo Limpieza completada.

REM Compilar con PyInstaller
echo.
echo [4/5] Compilando aplicacion...
echo Esto puede tardar varios minutos...
echo.

pyinstaller --noconfirm ^
    --name "TurinPOS" ^
    --windowed ^
    --onedir ^
    --clean ^
    --add-data "%CTK_PATH%;customtkinter" ^
    --hidden-import customtkinter ^
    --hidden-import tkcalendar ^
    --hidden-import PIL ^
    --hidden-import PIL._tkinter_finder ^
    --hidden-import requests ^
    app.py

if errorlevel 1 (
    echo.
    echo ERROR: La compilacion fallo
    echo Revisa los mensajes de error arriba
    pause
    exit /b 1
)

REM Verificar que se creo el ejecutable
echo.
echo [5/5] Verificando resultado...
if exist "dist\TurinPOS\TurinPOS.exe" (
    echo.
    echo ========================================
    echo   COMPILACION EXITOSA!
    echo ========================================
    echo.
    echo El ejecutable se encuentra en:
    echo   dist\TurinPOS\TurinPOS.exe
    echo.
    echo La carpeta "dist\TurinPOS" contiene todo lo necesario.
    echo Puedes copiar toda esa carpeta a donde quieras.
    echo.
    echo Para crear un instalador, usa Inno Setup con el archivo installer.iss
    echo.
) else (
    echo.
    echo ERROR: No se encontro el ejecutable en dist\TurinPOS\
    echo Revisa los mensajes de error arriba
)

echo.
pause
