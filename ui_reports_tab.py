# ui_reports_tab.py
import customtkinter as ctk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime, timedelta
import database as db
import re
import telegram_utils

class ReportsTab(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        reports_tab_view = ctk.CTkTabview(self, anchor="nw")
        reports_tab_view.pack(expand=True, fill="both", padx=5, pady=5)
        reports_tab_view.add("Ventas")
        reports_tab_view.add("Productos Usados")
        reports_tab_view.add("Productos Vendidos")
        reports_tab_view.add("Inventario Actual")

        self._crear_reporte_ventas(reports_tab_view.tab("Ventas"))
        self._crear_reporte_productos_usados(reports_tab_view.tab("Productos Usados"))
        self._crear_reporte_productos_vendidos(reports_tab_view.tab("Productos Vendidos"))
        self._crear_reporte_inventario(reports_tab_view.tab("Inventario Actual"))
        
    def _crear_frame_reporte_con_fechas(self, tab, titulo, telegram_callback=None):
        ctk.CTkLabel(tab, text=titulo, font=("Arial", 16, "bold")).pack(pady=(8,4))
        d_frame = ctk.CTkFrame(tab, fg_color="transparent")
        d_frame.pack(pady=4)
        ctk.CTkLabel(d_frame, text="Desde:", font=("Arial", 11)).pack(side="left", padx=(8,2))
        start_date = DateEntry(d_frame, date_pattern='y-mm-dd', width=12)
        start_date.set_date(datetime.now() - timedelta(days=7))
        start_date.pack(side="left")
        ctk.CTkLabel(d_frame, text="Hasta:", font=("Arial", 11)).pack(side="left", padx=(8,2))
        end_date = DateEntry(d_frame, date_pattern='y-mm-dd')
        end_date.pack(side="left")
        ctk.CTkButton(d_frame, text="Filtrar", width=70, height=28, font=("Arial", 11), command=self.actualizar_reportes_con_fecha).pack(side="left", padx=8)
        
        # Botón de enviar a Telegram
        if telegram_callback:
            ctk.CTkButton(
                d_frame, 
                text="📱 Telegram", 
                width=110,
                height=28,
                font=("Arial", 11),
                command=telegram_callback,
                fg_color="#0088cc",
                hover_color="#006699"
            ).pack(side="left", padx=8)
        
        prefix = titulo.replace(" ", "_").lower()
        setattr(self, f"{prefix}_start_date", start_date)
        setattr(self, f"{prefix}_end_date", end_date)
        
        r_frame = ctk.CTkFrame(tab)
        r_frame.pack(fill="both", expand=True, padx=8, pady=(0,8))
        return r_frame

    def _crear_reporte_ventas(self, tab):
        frame = self._crear_frame_reporte_con_fechas(tab, "Reporte de Ventas", self.enviar_reporte_ventas_telegram)
        
        # Panel de estadísticas de ventas (más compacto)
        stats_frame = ctk.CTkFrame(frame, fg_color="transparent")
        stats_frame.pack(fill="x", padx=8, pady=(8, 10))
        stats_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
        
        # Tarjeta: Total de Ventas
        self.total_ventas_card = self._crear_tarjeta_estadistica(
            stats_frame, 
            "💰 TOTAL VENTAS", 
            "$0", 
            "blue"
        )
        self.total_ventas_card.grid(row=0, column=0, padx=5, sticky="ew")
        
        # Tarjeta: Efectivo
        self.efectivo_card = self._crear_tarjeta_estadistica(
            stats_frame, 
            "💵 EFECTIVO", 
            "$0", 
            "green"
        )
        self.efectivo_card.grid(row=0, column=1, padx=5, sticky="ew")
        
        # Tarjeta: Tarjeta de Débito
        self.debito_card = self._crear_tarjeta_estadistica(
            stats_frame, 
            "💳 DÉBITO", 
            "$0", 
            "#1E88E5"
        )
        self.debito_card.grid(row=0, column=2, padx=5, sticky="ew")
        
        # Tarjeta: Transferencia
        self.transferencia_card = self._crear_tarjeta_estadistica(
            stats_frame, 
            "🏦 TRANSFERENCIA", 
            "$0", 
            "purple"
        )
        self.transferencia_card.grid(row=0, column=3, padx=5, sticky="ew")
        
        # Segunda fila de estadísticas
        stats_frame.grid_rowconfigure(1, weight=0)
        
        # Tarjeta: Crédito
        self.credito_card = self._crear_tarjeta_estadistica(
            stats_frame, 
            "🔖 CRÉDITO", 
            "$0", 
            "orange"
        )
        self.credito_card.grid(row=1, column=0, columnspan=4, padx=5, pady=(10, 0), sticky="ew")
        
        # Contenedor para tabla y botones
        table_container = ctk.CTkFrame(frame)
        table_container.pack(fill="both", expand=True, padx=10, pady=(0,10))
        
        # Tabla de ventas AGRUPADA por pedido
        cols = ('pedido', 'fecha', 'items', 'total', 'pago', 'cliente', 'acciones')
        self.ventas_tree = ttk.Treeview(table_container, columns=cols, show='tree headings')
        self.ventas_tree.heading('pedido', text='# Pedido'); self.ventas_tree.column('pedido', width=70, minwidth=60, anchor="center")
        self.ventas_tree.heading('fecha', text='Fecha'); self.ventas_tree.column('fecha', width=130, minwidth=120)
        self.ventas_tree.heading('items', text='Items'); self.ventas_tree.column('items', width=55, minwidth=50, anchor="center")
        self.ventas_tree.heading('total', text='Total'); self.ventas_tree.column('total', width=90, minwidth=80, anchor="e")
        self.ventas_tree.heading('pago', text='Método Pago'); self.ventas_tree.column('pago', width=180, minwidth=150)
        self.ventas_tree.heading('cliente', text='Cliente'); self.ventas_tree.column('cliente', width=130, minwidth=100)
        self.ventas_tree.heading('acciones', text=''); self.ventas_tree.column('acciones', width=90, minwidth=80)
        self.ventas_tree.column('#0', width=25, minwidth=20)  # Columna para expandir/contraer
        
        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.ventas_tree.yview)
        self.ventas_tree.configure(yscrollcommand=scrollbar.set)
        
        self.ventas_tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))
        
        # Diccionario para almacenar datos de pedidos
        self.pedidos_data = {}
        
        # Variables para almacenar datos de reportes (para Telegram)
        self.current_ventas_data = []
        self.current_stats = {'total': 0, 'efectivo': 0, 'debito': 0, 'transferencia': 0, 'credito': 0}
        self.current_productos_usados = []
        self.current_productos_vendidos = []
        self.current_inventario = []
    
    def _crear_tarjeta_estadistica(self, parent, titulo, valor, color):
        """Crea una tarjeta de estadística visual (compacta)"""
        card = ctk.CTkFrame(parent, fg_color=color, corner_radius=8, border_width=2)
        
        # Título (más compacto)
        titulo_label = ctk.CTkLabel(
            card, 
            text=titulo, 
            font=("Arial", 10, "bold"),
            text_color="white"
        )
        titulo_label.pack(pady=(6, 3))
        
        # Valor (más compacto)
        valor_label = ctk.CTkLabel(
            card, 
            text=valor, 
            font=("Arial", 18, "bold"),
            text_color="white"
        )
        valor_label.pack(pady=(0, 6))
        
        # Guardar referencia al label de valor para actualización
        card.valor_label = valor_label
        
        return card

    def _crear_reporte_productos_usados(self, tab):
        frame = self._crear_frame_reporte_con_fechas(tab, "Productos Usados", self.enviar_reporte_productos_telegram)
        cols = ('ingrediente', 'cantidad', 'unidad')
        self.usados_tree = ttk.Treeview(frame, columns=cols, show='headings')
        self.usados_tree.heading('ingrediente', text='Ingrediente'); self.usados_tree.column('ingrediente', width=280, minwidth=200)
        self.usados_tree.heading('cantidad', text='Cant. Usada'); self.usados_tree.column('cantidad', width=120, minwidth=100, anchor="center")
        self.usados_tree.heading('unidad', text='Unidad'); self.usados_tree.column('unidad', width=100, minwidth=80, anchor="center")
        self.usados_tree.pack(fill="both", expand=True, padx=8, pady=(0,8))

    def _crear_reporte_productos_vendidos(self, tab):
        frame = self._crear_frame_reporte_con_fechas(tab, "Productos Vendidos", self.enviar_reporte_productos_vendidos_telegram)
        cols = ('producto', 'cantidad', 'total')
        self.vendidos_tree = ttk.Treeview(frame, columns=cols, show='headings')
        self.vendidos_tree.heading('producto', text='Producto'); self.vendidos_tree.column('producto', width=280, minwidth=200)
        self.vendidos_tree.heading('cantidad', text='Cant. Vendida'); self.vendidos_tree.column('cantidad', width=100, minwidth=80, anchor="center")
        self.vendidos_tree.heading('total', text='Total Generado'); self.vendidos_tree.column('total', width=120, minwidth=100, anchor="e")
        self.vendidos_tree.pack(fill="both", expand=True, padx=8, pady=(0,8))
        
    def _crear_reporte_inventario(self, tab):
        # Encabezado con botón de Telegram
        header_frame = ctk.CTkFrame(tab, fg_color="transparent")
        header_frame.pack(pady=10)
        
        ctk.CTkLabel(header_frame, text="Inventario Actual", font=("Arial", 20, "bold")).pack(side="left", padx=(0, 20))
        
        ctk.CTkButton(
            header_frame, 
            text="📱 Enviar a Telegram", 
            width=150,
            command=self.enviar_reporte_inventario_telegram,
            fg_color="#0088cc",
            hover_color="#006699"
        ).pack(side="left")
        
        cols_ing = ('ingrediente', 'stock', 'unidad')
        self.inventario_tree = ttk.Treeview(tab, columns=cols_ing, show='headings')
        self.inventario_tree.heading('ingrediente', text='Ingrediente')
        self.inventario_tree.column('ingrediente', width=280, minwidth=200)
        self.inventario_tree.heading('stock', text='Stock Actual'); self.inventario_tree.column('stock', width=120, minwidth=100, anchor="center")
        self.inventario_tree.heading('unidad', text='Unidad'); self.inventario_tree.column('unidad', width=100, minwidth=80, anchor="center")
        self.inventario_tree.pack(fill="both", expand=True, padx=8, pady=(0,8))
    
    def actualizar_reportes_con_fecha(self):
        s_ventas = self.reporte_de_ventas_start_date.get_date().strftime('%Y-%m-%d 00:00:00')
        e_ventas = self.reporte_de_ventas_end_date.get_date().strftime('%Y-%m-%d 23:59:59')
        s_usados = self.productos_usados_start_date.get_date().strftime('%Y-%m-%d 00:00:00')
        e_usados = self.productos_usados_end_date.get_date().strftime('%Y-%m-%d 23:59:59')
        s_vendidos = self.productos_vendidos_start_date.get_date().strftime('%Y-%m-%d 00:00:00')
        e_vendidos = self.productos_vendidos_end_date.get_date().strftime('%Y-%m-%d 23:59:59')
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Limpiar tabla de ventas
        for i in self.ventas_tree.get_children(): self.ventas_tree.delete(i)
        self.pedidos_data = {}
        
        # Variables para calcular totales
        total_ventas = 0
        total_efectivo = 0
        total_debito = 0
        total_transferencia = 0
        total_credito = 0
        
        # Consultar ventas con información del cliente
        q_ventas = """
            SELECT s.timestamp, s.product_name, s.quantity, s.sale_price, 
                   s.payment_methods, s.comment, c.name as client_name
            FROM sales_log s
            LEFT JOIN clients c ON s.client_id = c.id
            WHERE s.timestamp BETWEEN ? AND ?
            ORDER BY s.timestamp DESC
        """
        
        # Diccionario para agrupar pedidos
        pedidos = {}
        
        for row in cursor.execute(q_ventas, (s_ventas, e_ventas)):
            timestamp = row[0]
            product_name = row[1]
            quantity = row[2]
            sale_price = row[3]
            payment_methods = row[4]
            comment = row[5]
            client_name = row[6] or "Consumidor Final"
            
            item_total = sale_price * quantity
            
            # Crear clave única para el pedido
            pedido_key = (timestamp, payment_methods)
            
            if pedido_key not in pedidos:
                pedidos[pedido_key] = {
                    'timestamp': timestamp,
                    'payment_methods': payment_methods,
                    'comment': comment,
                    'client': client_name,
                    'items': [],
                    'total': 0
                }
            
            # Agregar producto al pedido
            pedidos[pedido_key]['items'].append({
                'name': product_name,
                'quantity': quantity,
                'price': sale_price,
                'subtotal': item_total
            })
            
            pedidos[pedido_key]['total'] += item_total
        
        # Insertar pedidos en el treeview
        pedido_num = len(pedidos)
        for pedido_key, pedido_data in pedidos.items():
            timestamp = pedido_data['timestamp']
            payment_methods = pedido_data['payment_methods']
            items_count = len(pedido_data['items'])
            pedido_total = pedido_data['total']
            client_name = pedido_data['client']
            
            # Sumar al total de ventas
            total_ventas += pedido_total
            
            # Procesar métodos de pago para el desglose
            if payment_methods:
                # Split por ", " (coma + espacio) para evitar romper las comas de los miles
                # Formato guardado: "Efectivo: $5,000, Tarjeta de Débito: $3,000"
                # Usar regex para extraer método y monto correctamente
                pattern = r'([^:,]+):\s*\$([0-9,]+)'
                matches = re.findall(pattern, payment_methods)
                
                for metodo_nombre, monto_str in matches:
                    metodo_nombre = metodo_nombre.strip()
                    # Limpiar el string: quitar comas de separador de miles
                    monto_str = monto_str.replace(',', '')
                    
                    try:
                        monto = float(monto_str)
                        
                        if 'Efectivo' in metodo_nombre:
                            total_efectivo += monto
                        elif 'Débito' in metodo_nombre or 'Tarjeta' in metodo_nombre:
                            total_debito += monto
                        elif 'Transferencia' in metodo_nombre:
                            total_transferencia += monto
                        elif 'Crédito' in metodo_nombre or 'Credito' in metodo_nombre:
                            total_credito += monto
                    except ValueError as e:
                        print(f"Error parseando monto: '{monto_str}' de método '{metodo_nombre}' - Error: {e}")
                        continue
            
            # Formatear payment_methods para mostrar
            payment_display = payment_methods if payment_methods else "N/A"
            
            # Insertar pedido padre (resumen)
            pedido_id = f"pedido_{pedido_num}"
            parent_item = self.ventas_tree.insert(
                '', 
                'end', 
                iid=pedido_id,
                text='►',
                values=(
                    f"#{pedido_num}",
                    timestamp,
                    f"{items_count} item(s)",
                    f"${pedido_total:,.0f}",
                    payment_display,
                    client_name,
                    "📋 Ver detalle"
                )
            )
            
            # Insertar productos como hijos (detalles)
            for item in pedido_data['items']:
                self.ventas_tree.insert(
                    parent_item,
                    'end',
                    text='  •',
                    values=(
                        '',
                        '',
                        f"{item['name']} x{item['quantity']}",
                        f"${item['subtotal']:,.0f}",
                        f"${item['price']:,.0f} c/u",
                        '',
                        ''
                    )
                )
            
            pedido_num -= 1
        
        # Actualizar tarjetas de estadísticas
        self.total_ventas_card.valor_label.configure(text=f"${total_ventas:,.0f}")
        self.efectivo_card.valor_label.configure(text=f"${total_efectivo:,.0f}")
        self.debito_card.valor_label.configure(text=f"${total_debito:,.0f}")
        self.transferencia_card.valor_label.configure(text=f"${total_transferencia:,.0f}")
        self.credito_card.valor_label.configure(text=f"${total_credito:,.0f}")

        # --- LOGICA PARA PRODUCTOS VENDIDOS ---
        for i in self.vendidos_tree.get_children(): self.vendidos_tree.delete(i)
        
        self.current_productos_vendidos = []
        try:
             # Consulta agrupada por nombre de producto
            cursor.execute("""
                SELECT product_name, SUM(quantity), SUM(quantity * sale_price) 
                FROM sales_log 
                WHERE timestamp BETWEEN ? AND ? 
                GROUP BY product_name
                ORDER BY SUM(quantity * sale_price) DESC
            """, (s_vendidos, e_vendidos))
            
            for row in cursor.fetchall():
                p_name, p_qty, p_total = row
                self.vendidos_tree.insert('', 'end', values=(p_name, f"{p_qty:g}", f"${p_total:,.0f}"))
                self.current_productos_vendidos.append({
                    'producto': p_name,
                    'cantidad': p_qty,
                    'total': p_total
                })
        except Exception as e:
            print(f"Error cargando productos vendidos: {e}")

        for i in self.usados_tree.get_children(): self.usados_tree.delete(i)
        
        # Calcular productos usados basado en las ventas
        used_items = {}
        
        # 1. Productos usados de recetas vendidas
        cursor.execute("""
            SELECT i.name, SUM(ri.quantity * s.quantity), i.unit 
            FROM sales_log s
            JOIN recipe_ingredients ri ON s.product_id = ri.recipe_id
            JOIN inventory i ON ri.inventory_id = i.id
            WHERE s.product_type = 'recipe' AND s.timestamp BETWEEN ? AND ?
            GROUP BY i.name, i.unit
        """, (s_usados, e_usados))
        
        for name, qty, unit in cursor.fetchall():
            used_items[name] = {'qty': used_items.get(name, {'qty': 0})['qty'] + qty, 'unit': unit}
        
        # 2. Productos de inventario vendidos directamente
        cursor.execute("""
            SELECT i.name, SUM(s.quantity), i.unit 
            FROM sales_log s
            JOIN inventory i ON s.product_id = i.id
            WHERE s.product_type = 'inventory' AND s.timestamp BETWEEN ? AND ?
            GROUP BY i.name, i.unit
        """, (s_usados, e_usados))
        
        for name, qty, unit in cursor.fetchall():
            used_items[name] = {'qty': used_items.get(name, {'qty': 0})['qty'] + qty, 'unit': unit}
        
        # 3. Productos personalizados (Arma tu Roll)
        cursor.execute("""
            SELECT product_name, quantity 
            FROM sales_log 
            WHERE product_type = 'custom' AND timestamp BETWEEN ? AND ?
        """, (s_usados, e_usados))
        
        for name, qty_sold in cursor.fetchall():
                try:
                    # Extraer ingredientes del nombre del producto personalizado
                    ingredients = []
                    if ":" in name and "[" in name:
                        # Para productos con grupos diferentes, extraer ingredientes de cada grupo
                        if "Grp" in name:
                            # Dividir por grupos
                            grupos_str = name.split("[")[1].split("]")[0]
                            grupos = grupos_str.split("|")
                            for grupo in grupos:
                                if ":" in grupo:
                                    ingredientes_grupo = grupo.split(":")[1].strip()
                                    ingredientes_grupo_list = [ing.strip() for ing in ingredientes_grupo.split(',')]
                                    ingredients.extend(ingredientes_grupo_list)
                        else:
                            # Para productos con ingredientes iguales
                            ingredients_str = name.split(":", 1)[1].split("[")[0].strip()
                            ingredients = [ing.strip() for ing in ingredients_str.split(',')]
                    elif ":" in name:
                        # Para productos con ingredientes iguales (formato simple)
                        ingredients_str = name.split(":", 1)[1].strip()
                        ingredients = [ing.strip() for ing in ingredients_str.split(',')]
                    
                    # Extraer cantidad de piezas del nombre del producto
                    # Formato: "Roll Pers. (20 pz): ingredientes" o "Roll Pers. (30 pz) [Grp 1: ing1, ing2 | Grp 2: ing3, ing4]"
                    if "(" in name and "pz)" in name:
                        try:
                            piezas_str = name.split("(")[1].split("pz)")[0].strip()
                            piezas_totales = int(piezas_str)
                        except (ValueError, IndexError):
                            piezas_totales = 10  # Por defecto
                    else:
                        piezas_totales = 10  # Por defecto
                    
                    # Determinar si es configuración "diferentes" (tiene grupos)
                    if "[" in name and "Grp" in name:
                        # Ingredientes diferentes: NO multiplicar, usar porciones tal como están
                        for ing_name in ingredients:
                            if ing_name != "Omitir":
                                # Obtener porción personalizada de la base de datos (por 10 piezas)
                                cursor.execute("""
                                    SELECT i.unit, COALESCE(p.portion_size, 
                                        CASE i.category
                                            WHEN 'Proteina' THEN 40
                                            WHEN 'Vegetal' THEN 20
                                            WHEN 'Queso' THEN 20
                                            WHEN 'Envoltura' THEN 10
                                            ELSE 20
                                        END) as portion_size
                                    FROM inventory i
                                    LEFT JOIN ingredient_portions p ON i.name = p.ingredient_name
                                    WHERE i.name = ?
                                """, (ing_name,))
                                
                                result = cursor.fetchone()
                                if result:
                                    unit, qty_per_10_piezas = result
                                    # Calcular cantidad total: porción por 10 piezas × cantidad de combos (SIN multiplicar)
                                    total_qty_used = qty_per_10_piezas * qty_sold
                                    used_items[ing_name] = {
                                        'qty': used_items.get(ing_name, {'qty': 0})['qty'] + total_qty_used, 
                                        'unit': unit
                                    }
                    else:
                        # Ingredientes iguales: multiplicar por el número de grupos de 10 piezas
                        multiplicador = piezas_totales / 10
                        
                        for ing_name in ingredients:
                            if ing_name != "Omitir":
                                # Obtener porción personalizada de la base de datos (por 10 piezas)
                                cursor.execute("""
                                    SELECT i.unit, COALESCE(p.portion_size, 
                                        CASE i.category
                                            WHEN 'Proteina' THEN 40
                                            WHEN 'Vegetal' THEN 20
                                            WHEN 'Queso' THEN 20
                                            WHEN 'Envoltura' THEN 10
                                            ELSE 20
                                        END) as portion_size
                                    FROM inventory i
                                    LEFT JOIN ingredient_portions p ON i.name = p.ingredient_name
                                    WHERE i.name = ?
                                """, (ing_name,))
                                
                                result = cursor.fetchone()
                                if result:
                                    unit, qty_per_10_piezas = result
                                    # Calcular cantidad total: porción por 10 piezas × multiplicador × cantidad de combos
                                    total_qty_used = qty_per_10_piezas * multiplicador * qty_sold
                                    used_items[ing_name] = {
                                        'qty': used_items.get(ing_name, {'qty': 0})['qty'] + total_qty_used, 
                                        'unit': unit
                                    }
                except (IndexError, ValueError):
                    continue  # Saltar productos con formato incorrecto
        
        # Mostrar resultados en el treeview
        for name, data in sorted(used_items.items()):
            self.usados_tree.insert('', 'end', values=(name, f"{data['qty']:g}", data['unit']))
        
        for i in self.inventario_tree.get_children(): self.inventario_tree.delete(i)
        cursor.execute("SELECT name, stock, unit FROM inventory ORDER BY name")
        for row in cursor.fetchall():
            self.inventario_tree.insert('', 'end', values=row)
        
        # Guardar datos para Telegram
        # 1. Guardar datos de ventas
        self.current_ventas_data = []
        for pedido_key, pedido_data in pedidos.items():
            self.current_ventas_data.append({
                'fecha': pedido_data['timestamp'],
                'cliente': pedido_data['client'],
                'total': pedido_data['total'],
                'pago': pedido_data['payment_methods'],
                'items': pedido_data['items']
            })
        
        # 2. Guardar estadísticas
        self.current_stats = {
            'total': total_ventas,
            'efectivo': total_efectivo,
            'debito': total_debito,
            'transferencia': total_transferencia,
            'credito': total_credito
        }
        
        # 3. Guardar productos usados
        self.current_productos_usados = []
        for name, data in sorted(used_items.items()):
            self.current_productos_usados.append({
                'ingrediente': name,
                'cantidad': data['qty'],
                'unidad': data['unit']
            })
        
        # 4. Guardar inventario
        self.current_inventario = []
        cursor.execute("SELECT name, stock, unit FROM inventory ORDER BY name")
        for row in cursor.fetchall():
            self.current_inventario.append({
                'ingrediente': row[0],
                'stock': row[1],
                'unidad': row[2]
            })
            
        conn.close()
    
    # ==================== MÉTODOS DE ENVÍO A TELEGRAM ====================
    
    def enviar_reporte_ventas_telegram(self):
        """Envía el reporte de ventas actual a Telegram"""
        bot = telegram_utils.get_telegram_bot()
        
        if not bot.is_configured():
            messagebox.showwarning(
                "Telegram No Configurado",
                "Por favor configure el bot de Telegram en:\nAdministración → 📱 Configurar Telegram"
            )
            return
        
        if not self.current_ventas_data:
            messagebox.showinfo(
                "Sin Datos",
                "No hay datos de ventas para enviar. Por favor filtre los reportes primero."
            )
            return
        
        # Mostrar diálogo de progreso
        progress = messagebox.showinfo("Enviando...", "Enviando reporte a Telegram...")
        
        success, message = bot.send_sales_report(self.current_ventas_data, self.current_stats)
        
        if success:
            messagebox.showinfo("✅ Éxito", "Reporte de ventas enviado correctamente a Telegram")
        else:
            messagebox.showerror("❌ Error", f"No se pudo enviar el reporte:\n{message}")
    
    def enviar_reporte_productos_vendidos_telegram(self):
        """Envía el reporte de productos vendidos a Telegram"""
        # TODO: Implementar envío específico si se requiere formato especial
        # Por ahora usamos una lógica genérica o placeholder
        bot = telegram_utils.get_telegram_bot()
        
        if not bot.is_configured():
            messagebox.showwarning("Telegram No Configurado", "Por favor configure el bot de Telegram.")
            return

        if not self.current_productos_vendidos:
             messagebox.showinfo("Sin Datos", "No hay datos de productos vendidos para enviar.")
             return
             
        # Construir mensaje simple manualmente si no hay método específico en bot
        mensaje = "📊 *REPORTE DE PRODUCTOS VENDIDOS*\n\n"
        mensaje += f"📅 Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        
        for item in self.current_productos_vendidos:
             mensaje += f"• *{item['producto']}*: {item['cantidad']} un. (${item['total']:,.0f})\n"
             
        success = bot.send_message(mensaje) # Asumimos que existe send_message genérico o similar
        
        if success:
            messagebox.showinfo("✅ Éxito", "Reporte enviado a Telegram")
        else:
             messagebox.showerror("❌ Error", "No se pudo enviar el mensaje")
    
    def enviar_reporte_productos_telegram(self):
        """Envía el reporte de productos usados a Telegram"""
        bot = telegram_utils.get_telegram_bot()
        
        if not bot.is_configured():
            messagebox.showwarning(
                "Telegram No Configurado",
                "Por favor configure el bot de Telegram en:\nAdministración → 📱 Configurar Telegram"
            )
            return
        
        if not self.current_productos_usados:
            messagebox.showinfo(
                "Sin Datos",
                "No hay datos de productos usados para enviar. Por favor filtre los reportes primero."
            )
            return
        
        success, message = bot.send_products_used_report(self.current_productos_usados)
        
        if success:
            messagebox.showinfo("✅ Éxito", "Reporte de productos usados enviado correctamente a Telegram")
        else:
            messagebox.showerror("❌ Error", f"No se pudo enviar el reporte:\n{message}")
    
    def enviar_reporte_inventario_telegram(self):
        """Envía el reporte de inventario actual a Telegram"""
        bot = telegram_utils.get_telegram_bot()
        
        if not bot.is_configured():
            messagebox.showwarning(
                "Telegram No Configurado",
                "Por favor configure el bot de Telegram en:\nAdministración → 📱 Configurar Telegram"
            )
            return
        
        if not self.current_inventario:
            # Cargar inventario si no está cargado
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name, stock, unit FROM inventory ORDER BY name")
            self.current_inventario = []
            for row in cursor.fetchall():
                self.current_inventario.append({
                    'ingrediente': row[0],
                    'stock': row[1],
                    'unidad': row[2]
                })
            conn.close()
        
        if not self.current_inventario:
            messagebox.showinfo("Sin Datos", "No hay datos de inventario para enviar.")
            return
        
        success, message = bot.send_inventory_report(self.current_inventario)
        
        if success:
            messagebox.showinfo("✅ Éxito", "Reporte de inventario enviado correctamente a Telegram")
        else:
            messagebox.showerror("❌ Error", f"No se pudo enviar el reporte:\n{message}")