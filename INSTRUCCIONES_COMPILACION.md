# 📦 INSTRUCCIONES DE COMPILACIÓN - TurinPOS

## 🎯 Método Recomendado: Usar Scripts Automáticos

### **Opción 1: Compilación Normal (RECOMENDADO)**
```bash
# Ejecutar el script de compilación
build.bat
```

**Resultado:**
- Carpeta `dist/TurinPOS/` con todos los archivos necesarios
- Ejecutable: `dist/TurinPOS/TurinPOS.exe`
- **Ventaja:** Inicia rápido, fácil de distribuir

---

### **Opción 2: Un Solo Archivo (Más Lento)**
```bash
# Compilar en un único .exe
build_onefile.bat
```

**Resultado:**
- Archivo único: `dist/TurinPOS.exe`
- **Desventaja:** Tarda más en iniciar (debe descomprimir todo)
- **Ventaja:** Un solo archivo portátil

---

## 🛠️ Comandos Manuales (Si prefieres hacerlo paso a paso)

### **1. Instalar PyInstaller**
```bash
pip install pyinstaller
```

### **2. Comando Completo (Múltiples Archivos)**
```bash
pyinstaller --noconfirm ^
    --name "TurinPOS" ^
    --windowed ^
    --onedir ^
    --clean ^
    --add-data "venv/Lib/site-packages/customtkinter;customtkinter" ^
    --hidden-import customtkinter ^
    --hidden-import tkcalendar ^
    --hidden-import PIL ^
    --hidden-import PIL._tkinter_finder ^
    --hidden-import requests ^
    app.py
```

### **3. Comando para Un Solo Archivo**
```bash
pyinstaller --noconfirm ^
    --name "TurinPOS" ^
    --windowed ^
    --onefile ^
    --clean ^
    --add-data "venv/Lib/site-packages/customtkinter;customtkinter" ^
    --hidden-import customtkinter ^
    --hidden-import tkcalendar ^
    --hidden-import PIL ^
    --hidden-import PIL._tkinter_finder ^
    --hidden-import requests ^
    app.py
```

---

## 📋 Explicación de Parámetros

| Parámetro | Descripción |
|-----------|-------------|
| `--name "TurinPOS"` | Nombre del ejecutable |
| `--windowed` | Sin consola (GUI pura) |
| `--onedir` | Múltiples archivos en carpeta |
| `--onefile` | Un solo ejecutable |
| `--clean` | Limpia cache antes de compilar |
| `--noconfirm` | No pedir confirmación |
| `--add-data` | Incluir archivos de CustomTkinter |
| `--hidden-import` | Módulos que PyInstaller no detecta automáticamente |

---

## ✅ Verificación Post-Compilación

### **Después de compilar, verifica:**

1. **Estructura de archivos (--onedir):**
```
dist/
└── TurinPOS/
    ├── TurinPOS.exe          ← Ejecutable principal
    ├── customtkinter/         ← Assets de la interfaz
    ├── _internal/             ← Librerías Python
    └── [otros archivos DLL]
```

2. **Archivo único (--onefile):**
```
dist/
└── TurinPOS.exe              ← Todo en uno
```

3. **Base de datos:**
   - La primera vez que ejecutes, se creará `sales.db` automáticamente
   - Puedes incluir una base de datos pre-configurada copiándola a la misma carpeta

---

## 🚀 Distribución

### **Opción 1: Carpeta ZIP (Más Fácil)**

```bash
# Comprimir la carpeta dist/TurinPOS
dist/TurinPOS/ → TurinPOS_v1.0.zip
```

**Instrucciones para el usuario:**
1. Descomprimir el ZIP
2. Ejecutar `TurinPOS.exe`
3. ¡Listo!

---

### **Opción 2: Instalador Profesional (Opcional)**

**Usando Inno Setup:**

1. **Instalar Inno Setup:**
   - Descargar de: https://jrsoftware.org/isdl.php

2. **Crear script de instalador:**
```iss
; Script básico para Inno Setup
[Setup]
AppName=TurinPOS
AppVersion=1.0
DefaultDirName={pf}\TurinPOS
DefaultGroupName=TurinPOS
OutputDir=.
OutputBaseFilename=TurinPOS_Setup

[Files]
Source: "dist\TurinPOS\*"; DestDir: "{app}"; Flags: recursesubdirs

[Icons]
Name: "{group}\TurinPOS"; Filename: "{app}\TurinPOS.exe"
Name: "{commondesktop}\TurinPOS"; Filename: "{app}\TurinPOS.exe"
```

3. **Compilar instalador:**
   - Abrir el script `.iss` con Inno Setup
   - Clic en "Compile"
   - Resultado: `TurinPOS_Setup.exe`

---

## ⚠️ Problemas Comunes y Soluciones

### **1. Error: "No module named 'customtkinter'"**
```bash
# Solución: Verificar que CustomTkinter esté instalado
pip install customtkinter

# Verificar ruta en --add-data
# Debe apuntar a tu instalación de Python
```

### **2. Ventana negra o consola visible**
```bash
# Asegúrate de usar --windowed
pyinstaller --windowed app.py
```

### **3. Falta la base de datos**
```bash
# La base de datos se crea automáticamente
# Pero puedes incluir una pre-configurada:
--add-data "sales.db;."
```

### **4. Error con PIL/Pillow**
```bash
# Instalar Pillow
pip install Pillow
```

### **5. Iconos o assets no se ven**
```bash
# Verificar que se incluyen los assets de customtkinter:
--add-data "ruta/customtkinter;customtkinter"
```

---

## 🔧 Optimizaciones Avanzadas

### **Reducir Tamaño del Ejecutable**

```bash
# 1. Usar UPX (compresor)
pyinstaller --upx-dir "C:\path\to\upx" app.py

# 2. Excluir módulos innecesarios
--exclude-module pytest
--exclude-module numpy
--exclude-module pandas
```

### **Agregar Icono**

```bash
# Agregar icono .ico al ejecutable
--icon="icon.ico"
```

### **Versión y Metadata (Windows)**

```bash
--version-file "version.txt"
```

Archivo `version.txt`:
```
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo([
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u'Tu Empresa'),
        StringStruct(u'FileDescription', u'TurinPOS - Sistema de Punto de Venta'),
        StringStruct(u'FileVersion', u'1.0.0.0'),
        StringStruct(u'ProductName', u'TurinPOS'),
        StringStruct(u'ProductVersion', u'1.0.0.0')])
    ]),
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
```

---

## 📊 Comparación: Onedir vs Onefile

| Aspecto | --onedir | --onefile |
|---------|----------|-----------|
| **Velocidad de inicio** | ⚡ Rápido | 🐌 Lento (3-5 seg) |
| **Tamaño total** | 📦 ~150-200 MB | 📦 ~100-150 MB |
| **Portabilidad** | 📁 Carpeta completa | 📄 Un solo archivo |
| **Actualización** | ✅ Fácil (reemplazar archivos) | ❌ Todo o nada |
| **Antivirus** | ✅ Menos problemas | ⚠️ Puede ser marcado |
| **Recomendado** | ✅ **SÍ** | ❌ Solo si es necesario |

---

## 🎓 Workflow Recomendado

```
1. Desarrollo
   ├─ Programar en Python
   ├─ Probar con: python app.py
   └─ Verificar funcionalidad

2. Pre-Compilación
   ├─ Actualizar requirements.txt
   ├─ Probar en entorno limpio
   └─ Limpiar cache: build.bat (automático)

3. Compilación
   ├─ Ejecutar: build.bat
   ├─ Verificar: dist/TurinPOS/TurinPOS.exe
   └─ Probar ejecutable

4. Distribución
   ├─ ZIP: Comprimir dist/TurinPOS
   ├─ O Instalador: Inno Setup
   └─ Enviar a usuarios

5. Actualización
   ├─ Modificar código
   ├─ Re-compilar
   └─ Distribuir nueva versión
```

---

## 📁 Estructura Final Recomendada

```
TurinPOS/
├── app.py                          # Código principal
├── database.py                     # Base de datos
├── ui_*.py                         # Módulos de interfaz
├── dialogs.py                      # Diálogos
├── telegram_utils.py               # Telegram
├── build.bat                       # Script de compilación ⭐
├── build_onefile.bat               # Compilación de un archivo
├── TurinPOS.spec                   # Configuración PyInstaller
├── requirements.txt                # Dependencias
├── INSTRUCCIONES_COMPILACION.md    # Este archivo
└── dist/                           # Resultado de compilación
    └── TurinPOS/
        └── TurinPOS.exe            # Ejecutable final ⭐
```

---

## 🌟 Inicio Rápido (TL;DR)

```bash
# 1. Instalar PyInstaller (solo una vez)
pip install pyinstaller

# 2. Compilar (opción más fácil)
build.bat

# 3. Resultado
dist/TurinPOS/TurinPOS.exe

# 4. Distribuir
# Comprimir carpeta dist/TurinPOS en ZIP
```

---

## ✅ Checklist de Compilación

- [ ] PyInstaller instalado (`pip install pyinstaller`)
- [ ] Todas las dependencias instaladas (`pip install -r requirements.txt`)
- [ ] Código probado y funcional (`python app.py`)
- [ ] Ejecutado `build.bat`
- [ ] Verificado `dist/TurinPOS/TurinPOS.exe` existe
- [ ] Probado el ejecutable en otra máquina (opcional)
- [ ] Creado ZIP o instalador para distribución

---

## 📞 Soporte

### **Si algo no funciona:**

1. **Revisar errores en pantalla** durante compilación
2. **Verificar versiones:**
   ```bash
   python --version        # Debe ser 3.8+
   pyinstaller --version   # Debe estar instalado
   pip list                # Ver todas las dependencias
   ```
3. **Limpiar todo y reintentar:**
   ```bash
   rmdir /s /q build dist
   del TurinPOS.spec
   build.bat
   ```

---

**TurinPOS - Sistema de Punto de Venta**  
*Compilación para Windows*  
*Optimizado y Listo para Distribuir* ✅





