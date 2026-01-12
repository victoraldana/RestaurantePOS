# database.py
import sqlite3
import os
import sys

def get_database_path():
    """Obtiene la ruta correcta de la base de datos tanto en desarrollo como en ejecutable de PyInstaller"""
    # Si estamos en un ejecutable de PyInstaller
    if getattr(sys, 'frozen', False):
        # PyInstaller: usar el directorio del ejecutable
        if hasattr(sys, '_MEIPASS'):
            # sys._MEIPASS es la carpeta temporal de PyInstaller
            # Necesitamos el directorio donde está el ejecutable, no la carpeta temporal
            if sys.platform == 'win32':
                # En Windows, sys.executable apunta al .exe
                base_path = os.path.dirname(os.path.abspath(sys.executable))
            else:
                # En otros sistemas
                base_path = os.path.dirname(os.path.abspath(sys.argv[0]))
        else:
            base_path = os.path.dirname(os.path.abspath(sys.argv[0]))
    else:
        # En desarrollo, usar el directorio del script
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    # Asegurar que el directorio existe
    os.makedirs(base_path, exist_ok=True)
    
    # Crear la ruta completa de la base de datos
    db_path = os.path.join(base_path, 'pos_database.db')
    return db_path

DB_NAME = get_database_path()

def setup_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    
    # Tabla de usuarios
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('administrador', 'cajero')),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        last_login DATETIME
    )''')
    
    # Tabla de clientes
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS clients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        email TEXT,
        address TEXT,
        notes TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, category TEXT,
        unit TEXT NOT NULL, stock REAL NOT NULL, price REAL DEFAULT NULL 
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS recipes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, price REAL NOT NULL
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS recipe_ingredients (
        recipe_id INTEGER, inventory_id INTEGER, quantity REAL NOT NULL,
        FOREIGN KEY(recipe_id) REFERENCES recipes(id) ON DELETE CASCADE,
        FOREIGN KEY(inventory_id) REFERENCES inventory(id) ON DELETE CASCADE,
        PRIMARY KEY (recipe_id, inventory_id)
    )''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sales_log (
        id INTEGER PRIMARY KEY, product_type TEXT NOT NULL, product_id INTEGER NOT NULL,
        product_name TEXT NOT NULL, quantity INTEGER NOT NULL, sale_price REAL NOT NULL,
        timestamp DATETIME NOT NULL, payment_methods TEXT, comment TEXT, 
        client_id INTEGER, user_id INTEGER,
        FOREIGN KEY(client_id) REFERENCES clients(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS configuracion (
        clave TEXT PRIMARY KEY, valor TEXT NOT NULL
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS stock_movements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL,
        movement_type TEXT NOT NULL,
        quantity REAL NOT NULL,
        notes TEXT,
        timestamp DATETIME NOT NULL,
        FOREIGN KEY (product_id) REFERENCES inventory (id)
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ingredient_portions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ingredient_name TEXT NOT NULL UNIQUE,
        portion_size REAL NOT NULL,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS cuentas_por_cobrar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER NOT NULL,
        monto REAL NOT NULL,
        saldo_pendiente REAL NOT NULL,
        fecha_credito DATETIME NOT NULL,
        estado TEXT NOT NULL CHECK(estado IN ('pendiente', 'pagado', 'parcial')),
        sale_timestamp DATETIME NOT NULL,
        payment_methods TEXT,
        comentario TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(client_id) REFERENCES clients(id)
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS pagos_credito (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cuenta_id INTEGER NOT NULL,
        monto_abonado REAL NOT NULL,
        fecha_pago DATETIME NOT NULL,
        metodo_pago TEXT NOT NULL,
        comentario TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(cuenta_id) REFERENCES cuentas_por_cobrar(id) ON DELETE CASCADE
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS gastos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        monto REAL NOT NULL,
        categoria TEXT,
        comentario TEXT NOT NULL,
        user_id INTEGER,
        fecha DATETIME NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )''')

    cursor.execute("SELECT COUNT(*) FROM inventory")
    if cursor.fetchone()[0] == 0:
        print("Database is empty. Populating with initial data...")
        _populate_initial_data(cursor)
    
    # Crear usuarios por defecto si no existen
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        print("Creating default users...")
        import hashlib
        admin_pass = hashlib.sha256("admin123".encode()).hexdigest()
        cajero_pass = hashlib.sha256("cajero123".encode()).hexdigest()
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("admin", admin_pass, "administrador"))
        cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", ("cajero", cajero_pass, "cajero"))
        print("Default users created: admin/admin123, cajero/cajero123")
    
    # Inicializar configuración de Telegram si no existe
    cursor.execute("SELECT COUNT(*) FROM configuracion WHERE clave IN ('telegram_bot_token', 'telegram_chat_id')")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT OR IGNORE INTO configuracion (clave, valor) VALUES ('telegram_bot_token', '')")
        cursor.execute("INSERT OR IGNORE INTO configuracion (clave, valor) VALUES ('telegram_chat_id', '')")
    
    cursor.execute("PRAGMA table_info(inventory)")
    if 'price' not in [c[1] for c in cursor.fetchall()]:
        cursor.execute("ALTER TABLE inventory ADD COLUMN price REAL DEFAULT NULL")
    
    cursor.execute("PRAGMA table_info(sales_log)")
    cols = [c[1] for c in cursor.fetchall()]
    if 'product_name' not in cols: cursor.execute("ALTER TABLE sales_log ADD COLUMN product_name TEXT NOT NULL DEFAULT ''")
    if 'payment_methods' not in cols: cursor.execute("ALTER TABLE sales_log ADD COLUMN payment_methods TEXT")
    if 'comment' not in cols: cursor.execute("ALTER TABLE sales_log ADD COLUMN comment TEXT")
    if 'client_id' not in cols: cursor.execute("ALTER TABLE sales_log ADD COLUMN client_id INTEGER")
    if 'user_id' not in cols: cursor.execute("ALTER TABLE sales_log ADD COLUMN user_id INTEGER")

    conn.commit()
    conn.close()

def _populate_initial_data(cursor):
    inventory_items = [
        ('Pollo', 'Proteina', 'gr', 5000, None), ('Carne', 'Proteina', 'gr', 5000, None), 
        ('Kaniikama', 'Proteina', 'gr', 2000, None), ('Salmón', 'Proteina', 'gr', 3000, None),
        ('Camarón', 'Proteina', 'gr', 3000, None), ('Pollo Teriyaki', 'Proteina', 'gr', 5000, None),
        ('Queso Crema', 'Queso', 'gr', 10000, None), ('Palta', 'Vegetal', 'gr', 5000, None), 
        ('Cebollín', 'Vegetal', 'gr', 2000, None), ('Champiñón', 'Vegetal', 'gr', 1500, None),
        ('Palmito', 'Vegetal', 'gr', 1500, None), ('Choclo', 'Vegetal', 'gr', 1000, None),
        ('Sésamo', 'Envoltura', 'gr', 1000, None), ('Nori', 'Envoltura', 'unidad', 100, None), 
        ('Panko (Tempura)', 'Envoltura', 'gr', 5000, None),
        ('Bebida en Lata', 'Bebida', 'unidad', 100, 1500),
        ('Salsa Soya', 'Adicional', 'unidad', 200, 500)
    ]
    cursor.executemany("INSERT INTO inventory (name, category, unit, stock, price) VALUES (?, ?, ?, ?, ?)", inventory_items)
    
    recipes_data = [
        ('Pollo, queso, cebollin', 2000, [('Pollo', 40), ('Queso Crema', 20), ('Cebollín', 10)]),
        ('Pollo, queso, palta', 2500, [('Pollo', 40), ('Queso Crema', 20), ('Palta', 25)]),
        ('Carne, queso, ceb/pal', 2800, [('Carne', 40), ('Queso Crema', 20), ('Cebollín', 5), ('Palta', 15)]),
    ]
    for name, price, ingredients in recipes_data:
        cursor.execute("INSERT INTO recipes (name, price) VALUES (?, ?)", (name, price))
        recipe_id = cursor.lastrowid
        for inv_name, qty in ingredients:
            cursor.execute("SELECT id FROM inventory WHERE name=?", (inv_name,)); inv_id = cursor.fetchone()[0]
            cursor.execute("INSERT INTO recipe_ingredients (recipe_id, inventory_id, quantity) VALUES (?, ?, ?)", (recipe_id, inv_id, qty))
    
    # Insertar configuración inicial de impresoras
    config_data = [
        ('impresora_caja', 'Microsoft Print to PDF'),
        ('impresora_cocina', 'Microsoft Print to PDF'),
        ('empresa_nombre', 'Sushi Control'),
        ('empresa_telefono', '0414-1234567'),
        ('empresa_direccion', 'Av. Principal, Local 123')
    ]
    cursor.executemany("INSERT OR IGNORE INTO configuracion (clave, valor) VALUES (?, ?)", config_data)
    
    print("Initial data populated successfully.")

def get_connection():
    return sqlite3.connect(DB_NAME)

def get_config_value(key, default=None):
    """Obtiene un valor de configuración de la base de datos"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT valor FROM configuracion WHERE clave = ?", (key,))
    result = cursor.fetchone()
    conn.close()
    value = result[0] if result else default
    print(f"DEBUG: get_config_value('{key}') = '{value}'")
    return value

def set_config_value(key, value):
    """Establece un valor de configuración en la base de datos"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO configuracion (clave, valor) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()

def authenticate_user(username, password):
    """Autentica un usuario y retorna sus datos si es válido"""
    import hashlib
    conn = get_connection()
    cursor = conn.cursor()
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute("SELECT id, username, role FROM users WHERE username = ? AND password = ?", (username, hashed_password))
    user = cursor.fetchone()
    
    if user:
        # Actualizar último login
        cursor.execute("UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?", (user[0],))
        conn.commit()
        conn.close()
        return {'id': user[0], 'username': user[1], 'role': user[2]}
    
    conn.close()
    return None

def change_user_password(username, new_password):
    """Cambia la contraseña de un usuario"""
    import hashlib
    conn = get_connection()
    cursor = conn.cursor()
    hashed_password = hashlib.sha256(new_password.encode()).hexdigest()
    cursor.execute("UPDATE users SET password = ? WHERE username = ?", (hashed_password, username))
    conn.commit()
    conn.close()

def get_all_users():
    """Obtiene todos los usuarios"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, role, created_at, last_login FROM users ORDER BY username")
    users = cursor.fetchall()
    conn.close()
    return users

def get_all_clients():
    """Obtiene todos los clientes"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, phone, email, address, notes FROM clients ORDER BY name")
    clients = cursor.fetchall()
    conn.close()
    return clients

def add_client(name, phone='', email='', address='', notes=''):
    """Agrega un nuevo cliente"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO clients (name, phone, email, address, notes) VALUES (?, ?, ?, ?, ?)", 
                   (name, phone, email, address, notes))
    client_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return client_id

def update_client(client_id, name, phone='', email='', address='', notes=''):
    """Actualiza un cliente existente"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE clients SET name=?, phone=?, email=?, address=?, notes=? WHERE id=?", 
                   (name, phone, email, address, notes, client_id))
    conn.commit()
    conn.close()

def delete_client(client_id):
    """Elimina un cliente"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM clients WHERE id=?", (client_id,))
    conn.commit()
    conn.close()

# ==================== CUENTAS POR COBRAR ====================

def add_cuenta_por_cobrar(client_id, monto, sale_timestamp, payment_methods, comentario=""):
    """Registra una nueva cuenta por cobrar (venta a crédito)"""
    from datetime import datetime
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO cuentas_por_cobrar 
        (client_id, monto, saldo_pendiente, fecha_credito, estado, sale_timestamp, payment_methods, comentario)
        VALUES (?, ?, ?, ?, 'pendiente', ?, ?, ?)
    """, (client_id, monto, monto, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 
          sale_timestamp, payment_methods, comentario))
    cuenta_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return cuenta_id

def get_cuentas_por_cobrar(estado=None):
    """Obtiene todas las cuentas por cobrar, opcionalmente filtradas por estado"""
    conn = get_connection()
    cursor = conn.cursor()
    
    if estado:
        query = """
            SELECT c.id, c.client_id, cl.name as client_name, c.monto, c.saldo_pendiente, 
                   c.fecha_credito, c.estado, c.comentario
            FROM cuentas_por_cobrar c
            JOIN clients cl ON c.client_id = cl.id
            WHERE c.estado = ?
            ORDER BY c.fecha_credito DESC
        """
        cursor.execute(query, (estado,))
    else:
        query = """
            SELECT c.id, c.client_id, cl.name as client_name, c.monto, c.saldo_pendiente, 
                   c.fecha_credito, c.estado, c.comentario
            FROM cuentas_por_cobrar c
            JOIN clients cl ON c.client_id = cl.id
            ORDER BY c.fecha_credito DESC
        """
        cursor.execute(query)
    
    cuentas = cursor.fetchall()
    conn.close()
    return cuentas

def add_pago_credito(cuenta_id, monto_abonado, metodo_pago, comentario=""):
    """Registra un pago (abono) a una cuenta por cobrar"""
    from datetime import datetime
    conn = get_connection()
    cursor = conn.cursor()
    
    # Obtener saldo pendiente actual
    cursor.execute("SELECT saldo_pendiente FROM cuentas_por_cobrar WHERE id=?", (cuenta_id,))
    result = cursor.fetchone()
    if not result:
        conn.close()
        return False
    
    saldo_actual = result[0]
    nuevo_saldo = saldo_actual - monto_abonado
    
    # Registrar el pago
    cursor.execute("""
        INSERT INTO pagos_credito (cuenta_id, monto_abonado, fecha_pago, metodo_pago, comentario)
        VALUES (?, ?, ?, ?, ?)
    """, (cuenta_id, monto_abonado, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), metodo_pago, comentario))
    
    # Actualizar saldo y estado de la cuenta
    if nuevo_saldo <= 0.01:  # Tolerancia para decimales
        nuevo_estado = 'pagado'
        nuevo_saldo = 0
    else:
        nuevo_estado = 'parcial'
    
    cursor.execute("""
        UPDATE cuentas_por_cobrar 
        SET saldo_pendiente = ?, estado = ?
        WHERE id = ?
    """, (nuevo_saldo, nuevo_estado, cuenta_id))
    
    conn.commit()
    conn.close()
    return True

def get_pagos_by_cuenta(cuenta_id):
    """Obtiene todos los pagos de una cuenta por cobrar"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, monto_abonado, fecha_pago, metodo_pago, comentario
        FROM pagos_credito
        WHERE cuenta_id = ?
        ORDER BY fecha_pago DESC
    """, (cuenta_id,))
    pagos = cursor.fetchall()
    conn.close()
    return pagos

# ==================== GASTOS ====================

def add_gasto(monto, comentario, user_id=None, categoria=None):
    """Registra un nuevo gasto"""
    from datetime import datetime
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO gastos (monto, categoria, comentario, user_id, fecha)
        VALUES (?, ?, ?, ?, ?)
    """, (monto, categoria, comentario, user_id, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    gasto_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return gasto_id

def get_gastos(fecha_inicio=None, fecha_fin=None):
    """Obtiene todos los gastos, opcionalmente filtrados por rango de fechas"""
    conn = get_connection()
    cursor = conn.cursor()
    
    if fecha_inicio and fecha_fin:
        query = """
            SELECT g.id, g.monto, g.categoria, g.comentario, g.fecha, u.username
            FROM gastos g
            LEFT JOIN users u ON g.user_id = u.id
            WHERE g.fecha BETWEEN ? AND ?
            ORDER BY g.fecha DESC
        """
        cursor.execute(query, (fecha_inicio, fecha_fin))
    else:
        query = """
            SELECT g.id, g.monto, g.categoria, g.comentario, g.fecha, u.username
            FROM gastos g
            LEFT JOIN users u ON g.user_id = u.id
            ORDER BY g.fecha DESC
        """
        cursor.execute(query)
    
    gastos = cursor.fetchall()
    conn.close()
    return gastos

def delete_gasto(gasto_id):
    """Elimina un gasto"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM gastos WHERE id=?", (gasto_id,))
    conn.commit()
    conn.close()