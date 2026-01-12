import tkinter
import customtkinter as ctk
from tkinter import ttk
import textwrap
import database as db # Asegúrate de que este módulo exista y funcione correctamente

class PosTab(ctk.CTkFrame):
    def __init__(self, master, app_callbacks):
        super().__init__(master, fg_color="transparent")
        self.app_callbacks = app_callbacks

        # Ahora solo mostramos el panel de pedido (productos en ventana emergente)
        self.pack_propagate(True)
        
        # Cargar productos para el selector
        self.todos_los_productos = []
        self.cargar_productos_pos()
        
        self._crear_panel_pedido()


    def _crear_panel_pedido(self):
        # Frame contenedor principal con borde
        container_frame = ctk.CTkFrame(self, border_width=2)
        container_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Frame scrollable para el contenido del pedido
        pedido_frame = ctk.CTkScrollableFrame(container_frame)
        pedido_frame.pack(fill="both", expand=True, padx=2, pady=(2, 0))
        
        # Título (más compacto)
        title_label = ctk.CTkLabel(pedido_frame, text="🛒 Pedido Actual", font=("Arial", 16, "bold"))
        title_label.pack(pady=6)
        
        # Botón para agregar productos (altura reducida)
        self.btn_add_product = ctk.CTkButton(
            pedido_frame,
            text="➕ AGREGAR PRODUCTO",
            command=self.abrir_selector_productos,
            height=45,
            font=("Arial", 13, "bold"),
            fg_color="green",
            hover_color="darkgreen"
        )
        self.btn_add_product.pack(fill="x", padx=6, pady=6)
        
        # Frame de cliente (más compacto)
        client_frame = ctk.CTkFrame(pedido_frame, fg_color="gray20")
        client_frame.pack(fill="x", padx=6, pady=(0, 6))
        
        # Botón seleccionar cliente
        self.btn_select_client = ctk.CTkButton(
            client_frame,
            text="👤 Cliente",
            command=self.app_callbacks.get('select_client'),
            height=30,
            width=90,
            fg_color="teal",
            hover_color="darkcyan",
            font=("Arial", 10, "bold")
        )
        self.btn_select_client.pack(side="left", padx=4, pady=4)
        
        # Label de cliente seleccionado
        self.client_label = ctk.CTkLabel(
            client_frame,
            text="Consumidor Final",
            font=("Arial", 10),
            text_color="yellow"
        )
        self.client_label.pack(side="left", padx=6, pady=4, fill="x", expand=True)

        # Frame para el treeview con scrollbar
        tree_frame = ctk.CTkFrame(pedido_frame)
        tree_frame.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        
        # Treeview para mostrar el pedido (altura de fila reducida)
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", rowheight=30, font=('Arial', 10), background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b")
        style.configure("Treeview.Heading", font=('Arial', 11, 'bold'))
        
        cols = ('qty', 'item', 'price', 'total')
        self.pedido_tree = ttk.Treeview(tree_frame, columns=cols, show='headings', height=8)
        self.pedido_tree.heading('qty', text='Cant.')
        self.pedido_tree.column('qty', width=55, anchor="center", minwidth=50)
        self.pedido_tree.heading('item', text='Producto')
        self.pedido_tree.column('item', width=280, anchor="w", minwidth=200)
        self.pedido_tree.heading('price', text='Precio U.')
        self.pedido_tree.column('price', width=90, anchor="e", minwidth=80)
        self.pedido_tree.heading('total', text='Total')
        self.pedido_tree.column('total', width=90, anchor="e", minwidth=80)
        self.pedido_tree.pack(side="left", fill="both", expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.pedido_tree.yview)
        self.pedido_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Frame para botones de acción dentro del scrollable
        action_buttons_frame = ctk.CTkFrame(pedido_frame, fg_color="transparent")
        action_buttons_frame.pack(fill="x", padx=8, pady=(6, 8))
        action_buttons_frame.grid_columnconfigure((0, 1), weight=1)
        
        ctk.CTkButton(action_buttons_frame, text="➕ Aumentar", command=lambda: self.app_callbacks['modificar_cantidad'](1), height=36, font=("Arial", 11, "bold")).grid(row=0, column=0, sticky="ew", padx=2)
        ctk.CTkButton(action_buttons_frame, text="➖ Disminuir", command=lambda: self.app_callbacks['modificar_cantidad'](-1), height=36, font=("Arial", 11, "bold")).grid(row=0, column=1, sticky="ew", padx=2)
        
        # ========== ÁREA FIJA EN LA PARTE INFERIOR (FUERA DEL SCROLLABLE) ==========
        # Frame fijo en la parte inferior para total y botones de pago
        bottom_fixed_frame = ctk.CTkFrame(container_frame, fg_color="gray20")
        bottom_fixed_frame.pack(fill="x", padx=2, pady=(0, 2))
        
        # Total del pedido
        self.total_label = ctk.CTkLabel(bottom_fixed_frame, text="💰 TOTAL: $0", font=("Arial", 18, "bold"), text_color="cyan")
        self.total_label.pack(pady=8)
        
        # Frame para botones de pago (SIEMPRE VISIBLES)
        payment_buttons_frame = ctk.CTkFrame(bottom_fixed_frame, fg_color="transparent")
        payment_buttons_frame.pack(fill="x", padx=8, pady=(0, 8))
        payment_buttons_frame.grid_columnconfigure((0, 1), weight=1)
        
        ctk.CTkButton(payment_buttons_frame, text="💳 Procesar Pago", command=self.app_callbacks['procesar_pago'], fg_color="green", hover_color="darkgreen", height=48, font=("Arial", 14, "bold")).grid(row=0, column=0, sticky="ew", padx=2)
        ctk.CTkButton(payment_buttons_frame, text="🗑️ Limpiar", command=self.app_callbacks['limpiar_pedido'], fg_color="red", hover_color="darkred", height=48, font=("Arial", 14, "bold")).grid(row=0, column=1, sticky="ew", padx=2)


    def cargar_productos_pos(self):
        """Carga productos (solo para mantener compatibilidad)"""
        self.todos_los_productos = []
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Cargar recetas
        cursor.execute("SELECT id, name, price FROM recipes ORDER BY name")
        for id, name, price in cursor.fetchall():
            self.todos_los_productos.append({
                'type': 'recipe', 'id': id, 'name': name, 'price': price, 'category': None
            })
        
        # Cargar inventario
        cursor.execute("SELECT id, name, price, category FROM inventory WHERE price IS NOT NULL ORDER BY name")
        for id, name, price, category in cursor.fetchall():
            self.todos_los_productos.append({
                'type': 'inventory', 'id': id, 'name': name, 'price': price, 'category': category
            })
            
        conn.close()


    def actualizar_vista_pedido(self, pedido_actual):
        for i in self.pedido_tree.get_children():
            self.pedido_tree.delete(i)

        total = 0
        for key, item in pedido_actual.items():
            key_str = f"{key[0]}_{key[1]}"
            item_total = item['price'] * item['qty']
            wrapped_name = "\n".join(textwrap.wrap(item['name'], 25))
            
            self.pedido_tree.insert('', 'end', iid=key_str, values=(
                item['qty'],
                wrapped_name,
                f"${item['price']:,.0f}",
                f"${item_total:,.0f}"
            ))
            total += item_total
        
        self.total_label.configure(text=f"💰 TOTAL: ${total:,.0f}")
    
    def update_client_display(self, client_name):
        """Actualiza el display del cliente seleccionado"""
        if client_name:
            self.client_label.configure(text=f"✓ {client_name}", text_color="lightgreen")
        else:
            self.client_label.configure(text="Consumidor Final", text_color="yellow")
    
    def abrir_selector_productos(self):
        """Abre la ventana de selección de productos"""
        ProductSelectorDialog(self, self.app_callbacks)


class ProductSelectorDialog(ctk.CTkToplevel):
    """Diálogo para seleccionar productos y agregarlos al pedido"""
    def __init__(self, parent, app_callbacks):
        super().__init__(parent)
        self.app_callbacks = app_callbacks
        
        self.title("Seleccionar Productos")
        
        # Obtener tamaño de pantalla y ajustar ventana
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # Calcular tamaño óptimo (90% de la pantalla o máximo 1240x700)
        window_width = min(int(screen_width * 0.90), 1240)
        window_height = min(int(screen_height * 0.85), 700)
        
        self.geometry(f"{window_width}x{window_height}")
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # Permitir cerrar con ESC
        self.bind('<Escape>', lambda e: self.destroy())
        
        # Variables
        self.categoria_actual = "Todas"
        self.termino_busqueda = ""
        self.todos_los_productos = []
        self.window_width = window_width
        
        self.create_widgets()
        self.cargar_productos()
        
    def create_widgets(self):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=8, pady=8)
        main_frame.grid_rowconfigure(3, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Título (más compacto)
        title_label = ctk.CTkLabel(
            main_frame,
            text="🛍️ Seleccionar Producto",
            font=("Arial", 20, "bold")
        )
        title_label.grid(row=0, column=0, pady=10, sticky="ew")
        
        # Panel de controles (más compacto)
        controles_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        controles_frame.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 8))
        controles_frame.grid_columnconfigure(0, weight=1)

        # Buscador (altura reducida)
        search_frame = ctk.CTkFrame(controles_frame, fg_color="transparent")
        search_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        search_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(search_frame, text="🔍", font=("Arial", 16)).grid(row=0, column=0, sticky="w", padx=(0, 5))

        self.buscador_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Buscar productos...",
            font=("Arial", 12),
            height=36
        )
        self.buscador_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.buscador_entry.bind("<KeyRelease>", self._filtrar_productos)

        self.btn_limpiar_busqueda = ctk.CTkButton(
            search_frame,
            text="✕",
            command=self._limpiar_busqueda,
            width=40,
            height=36,
            font=("Arial", 14, "bold"),
            fg_color="red",
            hover_color="darkred"
        )
        self.btn_limpiar_busqueda.grid(row=0, column=2)
        
        # Categorías (altura reducida)
        ctk.CTkLabel(controles_frame, text="📁 Categorías:", font=("Arial", 12, "bold")).grid(row=1, column=0, sticky="w", pady=(0, 4))
        
        self.categorias_frame = ctk.CTkScrollableFrame(
            controles_frame,
            fg_color="transparent",
            orientation="horizontal",
            height=50
        )
        self.categorias_frame.grid(row=2, column=0, sticky="ew")

        self._cargar_categorias()
        
        # Grid de productos (scrollable) - calcular columnas dinámicamente
        scrollable_frame = ctk.CTkScrollableFrame(main_frame)
        scrollable_frame.grid(row=3, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.grid_container = scrollable_frame
        
        # Calcular número de columnas basado en ancho de ventana
        num_cols = max(4, min(6, self.window_width // 200))
        for col in range(num_cols):
            self.grid_container.grid_columnconfigure(col, weight=1)
        
        self.num_columns = num_cols
        
        # Botón cerrar (más compacto)
        close_button = ctk.CTkButton(
            main_frame,
            text="❌ Cerrar",
            command=self.destroy,
            height=40,
            font=("Arial", 13, "bold"),
            fg_color="gray",
            hover_color="darkgray"
        )
        close_button.grid(row=4, column=0, pady=8, padx=8, sticky="ew")

    def _cargar_categorias(self):
        for w in self.categorias_frame.winfo_children():
            w.destroy()

        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM inventory WHERE category IS NOT NULL ORDER BY category")
        categorias = ["Todas"] + [row[0] for row in cursor.fetchall()]
        conn.close()

        for categoria in categorias:
            btn = ctk.CTkButton(
                self.categorias_frame,
                text=categoria,
                command=lambda c=categoria: self._seleccionar_categoria(c),
                height=36,
                width=100,
                font=("Arial", 11, "bold"),
                fg_color="#4CAF50" if categoria == self.categoria_actual else "gray",
                hover_color="darkgreen" if categoria == self.categoria_actual else "darkgray"
            )
            btn.pack(side="left", padx=4, pady=4)

    def _seleccionar_categoria(self, categoria):
        self.categoria_actual = categoria
        self._cargar_categorias()
        self._mostrar_productos_filtrados()

    def _filtrar_productos(self, event):
        self.termino_busqueda = self.buscador_entry.get().lower()
        self._mostrar_productos_filtrados()

    def _limpiar_busqueda(self):
        self.buscador_entry.delete(0, 'end')
        self.termino_busqueda = ""
        self._mostrar_productos_filtrados()

    def cargar_productos(self):
        """Carga todos los productos disponibles"""
        self.todos_los_productos = []
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Cargar recetas
        cursor.execute("SELECT id, name, price FROM recipes ORDER BY name")
        for id, name, price in cursor.fetchall():
            self.todos_los_productos.append({
                'type': 'recipe', 'id': id, 'name': name, 'price': price, 'category': None
            })
        
        # Cargar inventario
        cursor.execute("SELECT id, name, price, category FROM inventory WHERE price IS NOT NULL ORDER BY name")
        for id, name, price, category in cursor.fetchall():
            self.todos_los_productos.append({
                'type': 'inventory', 'id': id, 'name': name, 'price': price, 'category': category
            })
        
        conn.close()
        self._mostrar_productos_filtrados()
    
    def _mostrar_productos_filtrados(self):
        for w in self.grid_container.winfo_children():
            w.destroy()

        productos_filtrados = []
        for producto in self.todos_los_productos:
            # Filtro de categoría
            cat_match = (self.categoria_actual == "Todas") or \
                        (producto['type'] == 'inventory' and producto.get('category') == self.categoria_actual)
            
            # Filtro de búsqueda
            search_match = (not self.termino_busqueda) or \
                           (self.termino_busqueda in producto['name'].lower())

            if cat_match and search_match:
                productos_filtrados.append(producto)
        
        # Agregar botón especial "Arma tu Roll"
        start_index = 0
        if self.categoria_actual == "Todas" and not self.termino_busqueda:
            self._crear_boton_producto(
                {'name': '🍣 Arma tu Roll', 'price': 'Personalizado'},
                self.app_callbacks['iniciar_arma_tu_roll'],
                0,
                especial=True
            )
            start_index = 1

        for i, data in enumerate(productos_filtrados):
            self._crear_boton_producto(
                data,
                lambda p=data: self._agregar_y_cerrar(p),
                i + start_index
            )

    def _crear_boton_producto(self, producto, comando, index, especial=False):
        row, col = divmod(index, self.num_columns)  # Columnas dinámicas
        price_txt = f"${producto['price']:,.0f}" if isinstance(producto['price'], (int, float)) else f"{producto['price']}"
        
        # Truncar nombre si es muy largo
        name = producto['name']
        if len(name) > 25:
            name = name[:22] + "..."
        
        btn = ctk.CTkButton(
            self.grid_container,
            text=f"{name}\n{price_txt}",
            command=comando,
            height=85,
            font=("Arial", 11, "bold"),
            fg_color="#007BFF" if especial else "green",
            hover_color="darkblue" if especial else "darkgreen",
            border_width=2
        )
        btn.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
    
    def _agregar_y_cerrar(self, producto):
        """Agrega el producto al pedido y cierra el diálogo"""
        self.app_callbacks['agregar_al_pedido'](producto)
        self.destroy()