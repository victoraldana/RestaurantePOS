@echo off
echo ========================================
echo   TURINPOS - UN SOLO ARCHIVO
echo ========================================
echo.
echo ADVERTENCIA: Este modo es mas lento al iniciar
echo Se recomienda usar build.bat para mejor rendimiento
echo.
pause

echo.
echo [1/5] Verificando entorno...
if not exist "app.py" (
    echo ERROR: No se encuentra app.py
    pause
    exit /b 1
)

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

echo.
echo [3/5] Limpiando compilaciones anteriores...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist

echo.
echo [4/5] Compilando en un solo archivo...
echo Esto tardara varios minutos...
echo.

pyinstaller --noconfirm ^
    --name "TurinPOS" ^
    --windowed ^
    --onefile ^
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
    pause
    exit /b 1
)

echo.
echo [5/5] Verificando resultado...
if exist "dist\TurinPOS.exe" (
    echo.
    echo ========================================
    echo   COMPILACION EXITOSA!
    echo ========================================
    echo.
    echo El ejecutable se encuentra en:
    echo   dist\TurinPOS.exe
    echo.
    echo NOTA: Este archivo tardara mas en iniciar
    echo debido a que debe extraer todo en memoria.
    echo.
) else (
    echo ERROR: No se encontro el ejecutable
)

echo.
pause
