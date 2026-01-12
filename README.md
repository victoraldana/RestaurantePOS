# 🍣 RestaurantePOS - Sistema de Punto de Venta

Sistema de punto de venta especializado para restaurantes de sushi y handrolls, desarrollado con Python y CustomTkinter.

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-5.2+-green)
![SQLite](https://img.shields.io/badge/SQLite-3-lightgrey?logo=sqlite)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📸 Capturas de Pantalla

### Inicio de Sesión
Sistema de autenticación con roles (Administrador / Cajero).

![Login](capturas/Captura%20de%20pantalla%202026-01-12%20190111.png)

### Punto de Venta
Interfaz principal para procesar ventas con visualización del pedido actual.

![Punto de Venta](capturas/Captura%20de%20pantalla%202026-01-12%20190127.png)

### Selección de Cliente
Gestión de clientes para asociar ventas y cuentas por cobrar.

![Selección de Cliente](capturas/Captura%20de%20pantalla%202026-01-12%20190135.png)

### Catálogo de Productos
Navegación por categorías con búsqueda de productos.

![Catálogo](capturas/Captura%20de%20pantalla%202026-01-12%20190144.png)

### Reportes de Ventas
Visualización de ventas por rango de fechas con totales por método de pago.

![Reportes](capturas/Captura%20de%20pantalla%202026-01-12%20190150.png)

### Panel de Administración
Gestión completa de inventario, recetas, clientes, usuarios e impresoras.

![Administración](capturas/Captura%20de%20pantalla%202026-01-12%20190157.png)

### Cuentas por Cobrar
Control de créditos otorgados a clientes con seguimiento de pagos.

![Cuentas por Cobrar](capturas/Captura%20de%20pantalla%202026-01-12%20190202.png)

## ✨ Características

### 🛒 Punto de Venta
- Catálogo de productos con categorías
- Asistente "Arma tu Roll" para rolls personalizados
- Múltiples métodos de pago (Efectivo, Débito, Transferencia, Crédito)
- Selección de clientes para ventas
- Impresión de recibos y comandas de cocina

### 📊 Reportes
- Ventas por rango de fechas
- Totales por método de pago
- Productos más vendidos
- Inventario actual
- Integración con Telegram para notificaciones

### ⚙️ Administración
- Gestión de inventario con control de stock
- Creación y edición de recetas con ingredientes
- Configuración de porciones por ingrediente
- Gestión de clientes y usuarios
- Configuración de impresoras (caja y cocina)

### 💳 Cuentas por Cobrar
- Registro de ventas a crédito
- Seguimiento de saldos pendientes
- Registro de abonos
- Historial de pagos

## 🛠️ Tecnologías

- **Python 3.8+**
- **CustomTkinter** - Interfaz gráfica moderna
- **SQLite** - Base de datos local
- **tkcalendar** - Selector de fechas
- **Pillow** - Manejo de imágenes
- **requests** - Comunicación con Telegram

## 📦 Instalación

1. **Clonar el repositorio:**
```bash
git clone https://github.com/victoraldana/RestaurantePOS.git
cd RestaurantePOS
```

2. **Crear entorno virtual (opcional pero recomendado):**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

3. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

4. **Ejecutar la aplicación:**
```bash
python app.py
```

## 🔑 Credenciales por Defecto

| Usuario | Contraseña | Rol |
|---------|------------|-----|
| admin | admin123 | Administrador |

> ⚠️ Se recomienda cambiar las credenciales después del primer inicio.

## 📁 Estructura del Proyecto

```
RestaurantePOS/
├── app.py                    # Aplicación principal
├── database.py               # Gestión de base de datos
├── dialogs.py                # Diálogos y ventanas modales
├── printing.py               # Sistema de impresión
├── print_utils.py            # Utilidades de impresión ESC/POS
├── printer_utils.py          # Configuración de impresoras
├── telegram_utils.py         # Integración con Telegram
├── ui_pos_tab.py             # Pestaña de punto de venta
├── ui_reports_tab.py         # Pestaña de reportes
├── ui_admin_tab.py           # Pestaña de administración
├── ui_cuentas_tab.py         # Pestaña de cuentas por cobrar
├── ui_login.py               # Ventana de login
├── ui_clients.py             # Gestión de clientes
├── ui_users.py               # Gestión de usuarios
├── ui_arma_tu_roll.py        # Asistente de rolls personalizados
├── ui_agregar_stock.py       # Agregar stock al inventario
├── ui_config_porciones.py    # Configuración de porciones
├── ui_printer_config.py      # Configuración de impresoras
├── requirements.txt          # Dependencias
└── capturas/                 # Capturas de pantalla
```

## 🖨️ Configuración de Impresoras

El sistema soporta impresoras térmicas de 48mm y 58mm mediante:
- Impresión directa por nombre de impresora Windows
- Comandos ESC/POS para formato de recibos
- Archivo de fallback si la impresora no está disponible

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/NuevaFuncionalidad`)
3. Commit tus cambios (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/NuevaFuncionalidad`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver [LICENSE](LICENSE) para más detalles.

---

Desarrollado con ❤️ para restaurantes de sushi y handrolls
