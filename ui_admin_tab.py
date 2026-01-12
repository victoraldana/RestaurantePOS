# ui_admin_tab.py
import tkinter
import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
import database as db
from ui_config_porciones import ConfigPorcionesDialog
from ui_printer_config import PrinterConfigDialog
from ui_agregar_stock import AgregarStockDialog
import telegram_utils

class AdminTab(ctk.CTkFrame):
    def __init__(self, master, app_callbacks, current_user):
        super().__init__(master, fg_color="transparent")
        self.main_app_refresh_callback = app_callbacks['refresh_all']
        self.current_user = current_user
        self._crear_dashboard_botones()
    
    def _crear_dashboard_botones(self):
        """Crea el dashboard principal con grid de botones (responsive)"""
        # Frame principal con scroll (más compacto)
        main_scroll = ctk.CTkScrollableFrame(self)
        main_scroll.pack(fill="both", expand=True, padx=12, pady=12)
        
        # Título (más compacto)
        titulo_frame = ctk.CTkFrame(main_scroll, fg_color="transparent")
        titulo_frame.pack(fill="x", pady=(0, 12))
        
        ctk.CTkLabel(titulo_frame, text="⚙️ Panel de Administración", 
                    font=("Arial", 20, "bold")).pack(side="left")
        
        ctk.CTkLabel(titulo_frame, text=f"{self.current_user['username']} ({self.current_user['role'].capitalize()})", 
                    font=("Arial", 10), text_color="gray").pack(side="right", padx=8)
        
        # Separador (más delgado)
        ctk.CTkFrame(main_scroll, height=1, fg_color="gray30").pack(fill="x", pady=(0, 12))
        
        # SECCIÓN: INVENTARIO
        self._crear_seccion(main_scroll, "📦 GESTIÓN DE INVENTARIO", [
            {"text": "📋 Ver Inventario", "command": self.ver_inventario, "color": "#1E88E5", "icon": "📋"},
            {"text": "➕ Agregar Producto", "command": self.abrir_dialogo_producto, "color": "green", "icon": "➕"},
            {"text": "📦 Agregar Stock", "command": self.abrir_dialogo_agregar_stock, "color": "#43A047", "icon": "📦"},
            {"text": "✏️ Editar Producto", "command": self.editar_producto_seleccionado, "color": "orange", "icon": "✏️"},
        ])
        
        # SECCIÓN: RECETAS
        self._crear_seccion(main_scroll, "🍱 GESTIÓN DE RECETAS", [
            {"text": "📋 Ver Recetas", "command": self.ver_recetas, "color": "#7B1FA2", "icon": "📋"},
            {"text": "➕ Crear Receta", "command": self.abrir_dialogo_receta, "color": "#8E24AA", "icon": "➕"},
            {"text": "✏️ Editar Receta", "command": self.editar_receta_seleccionada, "color": "#9C27B0", "icon": "✏️"},
        ])
        
        # SECCIÓN: CLIENTES Y USUARIOS
        self._crear_seccion(main_scroll, "👥 GESTIÓN DE PERSONAS", [
            {"text": "👥 Gestión de Clientes", "command": self.abrir_gestion_clientes, "color": "teal", "icon": "👥"},
            {"text": "👤 Gestión de Usuarios", "command": self.abrir_gestion_usuarios, "color": "#00897B", "icon": "👤"},
        ])
        
        # SECCIÓN: CONFIGURACIÓN
        self._crear_seccion(main_scroll, "⚙️ CONFIGURACIÓN DEL SISTEMA", [
            {"text": "🍣 Config. Porciones y Precios", "command": self.abrir_config_porciones, "color": "#5E35B1", "icon": "🍣"},
            {"text": "🖨️ Config. Impresoras", "command": self.abrir_config_impresoras, "color": "#3949AB", "icon": "🖨️"},
            {"text": "📱 Config. Telegram Bot", "command": self.abrir_config_telegram, "color": "#0088cc", "icon": "📱"},
        ])
        
        # SECCIÓN: HERRAMIENTAS
        self._crear_seccion(main_scroll, "🛠️ HERRAMIENTAS", [
            {"text": "🧪 Limpiar Datos de Prueba", "command": self.limpiar_datos_pruebas, "color": "orange", "icon": "🧪"},
            {"text": "📊 Generar Reportes", "command": lambda: messagebox.showinfo("Próximamente", "Función en desarrollo"), "color": "gray", "icon": "📊"},
        ])
    
    def _crear_seccion(self, parent, titulo, botones):
        """Crea una sección con su título y grid de botones (compacta)"""
        # Frame de la sección (más compacto)
        seccion_frame = ctk.CTkFrame(parent, fg_color="gray15", corner_radius=10)
        seccion_frame.pack(fill="x", pady=(0, 12))
        
        # Título de la sección (más pequeño)
        titulo_label = ctk.CTkLabel(seccion_frame, text=titulo, font=("Arial", 14, "bold"), 
                                    anchor="w", text_color="lightblue")
        titulo_label.pack(fill="x", padx=12, pady=(10, 8))
        
        # Grid de botones (más compacto)
        botones_grid = ctk.CTkFrame(seccion_frame, fg_color="transparent")
        botones_grid.pack(fill="x", padx=10, pady=(0, 10))
        
        # Configurar columnas (4 botones por fila)
        for i in range(4):
            botones_grid.grid_columnconfigure(i, weight=1)
        
        # Crear botones (más compactos)
        for idx, boton_info in enumerate(botones):
            row = idx // 4
            col = idx % 4
            
            btn = ctk.CTkButton(
                botones_grid,
                text=boton_info["text"],
                command=boton_info["command"],
                height=75,
                font=("Arial", 12, "bold"),
                fg_color=boton_info["color"],
                hover_color=self._get_darker_color(boton_info["color"]),
                corner_radius=8,
                border_width=2,
                border_color="gray40"
            )
            btn.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
    
    def _get_darker_color(self, color):
        """Retorna una versión más oscura del color para hover"""
        darker_colors = {
            "green": "darkgreen",
            "orange": "darkorange",
            "teal": "darkcyan",
            "gray": "darkgray",
            "#1E88E5": "#1565C0",
            "#43A047": "#2E7D32",
            "#7B1FA2": "#6A1B9A",
            "#8E24AA": "#7B1FA2",
            "#9C27B0": "#7B1FA2",
            "#00897B": "#00695C",
            "#5E35B1": "#4527A0",
            "#3949AB": "#283593"
        }
        return darker_colors.get(color, "gray")
    
    def ver_inventario(self):
        """Abre ventana para ver el inventario completo"""
        InventarioViewDialog(self)
    
    def editar_producto_seleccionado(self):
        """Abre diálogo para seleccionar y editar un producto"""
        SeleccionarProductoDialog(self, self._callback_editar_producto)
    
    def _callback_editar_producto(self, product_id):
        """Callback para editar un producto seleccionado"""
        self.abrir_dialogo_producto(product_id)
    
    def ver_recetas(self):
        """Abre ventana para ver las recetas completas"""
        RecetasViewDialog(self)
    
    def editar_receta_seleccionada(self):
        """Abre diálogo para seleccionar y editar una receta"""
        SeleccionarRecetaDialog(self, self._callback_editar_receta)
    
    def _callback_editar_receta(self, recipe_id):
        """Callback para editar una receta seleccionada"""
        self.abrir_dialogo_receta(recipe_id)

    def cargar_datos_admin(self):
        """Método dummy para compatibilidad con código antiguo"""
        pass

    def abrir_dialogo_producto(self, product_id=None):
        dialog = ctk.CTkToplevel(self); dialog.geometry("400x350"); dialog.transient(self); dialog.grab_set()
        if product_id:
            dialog.title("Editar Producto"); conn = db.get_connection(); data = conn.execute("SELECT name, category, unit, stock, price FROM inventory WHERE id=?", (product_id,)).fetchone(); conn.close()
        else: dialog.title("Añadir Producto"); data = ("", "", "", 0, "")
        ctk.CTkLabel(dialog, text="Nombre:").grid(row=0, column=0, padx=10, pady=5, sticky="w"); name_entry = ctk.CTkEntry(dialog, width=250); name_entry.insert(0, data[0]); name_entry.grid(row=0, column=1, padx=10, pady=5)
        ctk.CTkLabel(dialog, text="Categoría:").grid(row=1, column=0, padx=10, pady=5, sticky="w"); cat_combo = ctk.CTkComboBox(dialog, values=["Proteina", "Vegetal", "Queso", "Envoltura", "Bebida", "Adicional", "Otro"]); cat_combo.set(data[1]); cat_combo.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(dialog, text="Unidad:").grid(row=2, column=0, padx=10, pady=5, sticky="w"); unit_combo = ctk.CTkComboBox(dialog, values=["gr", "unidad", "ml"]); unit_combo.set(data[2]); unit_combo.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(dialog, text="Stock:").grid(row=3, column=0, padx=10, pady=5, sticky="w"); stock_entry = ctk.CTkEntry(dialog); stock_entry.insert(0, data[3]); stock_entry.grid(row=3, column=1, padx=10, pady=5, sticky="ew")
        ctk.CTkLabel(dialog, text="Precio Venta (opcional):").grid(row=4, column=0, padx=10, pady=5, sticky="w"); price_entry = ctk.CTkEntry(dialog, placeholder_text="Dejar vacío si no se vende solo"); price_entry.insert(0, data[4] if data[4] is not None else ""); price_entry.grid(row=4, column=1, padx=10, pady=5, sticky="ew")
        def save():
            name, cat, unit, stock_str, price_str = name_entry.get(), cat_combo.get(), unit_combo.get(), stock_entry.get(), price_entry.get()
            if not all([name, cat, unit, stock_str]): messagebox.showerror("Error", "Nombre, categoría, unidad y stock son requeridos.", parent=dialog); return
            try:
                stock = float(stock_str); price = float(price_str) if price_str else None
                conn = db.get_connection()
                if product_id: conn.execute("UPDATE inventory SET name=?, category=?, unit=?, stock=?, price=? WHERE id=?", (name, cat, unit, stock, price, product_id))
                else: conn.execute("INSERT INTO inventory (name, category, unit, stock, price) VALUES (?, ?, ?, ?, ?)", (name, cat, unit, stock, price))
                conn.commit(); conn.close(); self.main_app_refresh_callback(); dialog.destroy()
            except sqlite3.IntegrityError: messagebox.showerror("Error", f"El producto '{name}' ya existe.", parent=dialog)
            except ValueError: messagebox.showerror("Error", "Stock y Precio deben ser números.", parent=dialog)
        ctk.CTkButton(dialog, text="Guardar", command=save, height=40).grid(row=5, column=1, padx=10, pady=20, sticky="e")


    def eliminar_producto_inventario(self):
        """Método obsoleto - eliminado en nueva versión del dashboard"""
        messagebox.showinfo("Información", "Use 'Ver Inventario' y seleccione el producto para eliminar.")

    def abrir_dialogo_receta(self, recipe_id=None):
        dialog = ctk.CTkToplevel(self); dialog.geometry("600x500"); dialog.transient(self); dialog.grab_set()
        conn = db.get_connection(); cursor = conn.cursor()
        if recipe_id:
            dialog.title("Editar Receta"); cursor.execute("SELECT name, price FROM recipes WHERE id=?", (recipe_id,)); recipe_name, recipe_price = cursor.fetchone()
            cursor.execute("SELECT i.id, i.name, ri.quantity, i.unit FROM recipe_ingredients ri JOIN inventory i ON ri.inventory_id = i.id WHERE ri.recipe_id=?", (recipe_id,)); current_ingredients = [{"id": r[0], "name": r[1], "qty": r[2], "unit": r[3]} for r in cursor.fetchall()]
        else: dialog.title("Crear Receta"); recipe_name, recipe_price = "", 0.0; current_ingredients = []
        info_frame = ctk.CTkFrame(dialog); info_frame.pack(fill=tkinter.X, padx=10, pady=10)
        ctk.CTkLabel(info_frame, text="Nombre:").grid(row=0, column=0, sticky="w"); name_entry = ctk.CTkEntry(info_frame, width=300); name_entry.insert(0, recipe_name); name_entry.grid(row=0, column=1, sticky="ew", padx=5)
        ctk.CTkLabel(info_frame, text="Precio:").grid(row=1, column=0, sticky="w"); price_entry = ctk.CTkEntry(info_frame); price_entry.insert(0, f"{recipe_price:g}"); price_entry.grid(row=1, column=1, sticky="ew", padx=5)
        info_frame.columnconfigure(1, weight=1)
        ing_frame = ctk.CTkFrame(dialog); ing_frame.pack(fill="both", expand=True, padx=10, pady=5); ing_frame.grid_columnconfigure(0, weight=1); ing_frame.grid_rowconfigure(0, weight=1)
        cols = ('nombre', 'cantidad', 'unidad'); ing_tree = ttk.Treeview(ing_frame, columns=cols, show='headings')
        ing_tree.heading('nombre', text='Nombre'); ing_tree.heading('cantidad', text='Cantidad'); ing_tree.heading('unidad', text='Unidad'); ing_tree.grid(row=0, column=0, sticky="nsew", rowspan=4)
        for ing in current_ingredients: ing_tree.insert('', 'end', values=(ing["name"], f"{ing['qty']:g}", ing["unit"]), iid=ing["id"])
        cursor.execute("SELECT id, name, unit FROM inventory ORDER BY name"); all_inventory = {name: (id, unit) for id, name, unit in cursor.fetchall()}; conn.close()
        controls_frame = ctk.CTkFrame(ing_frame, fg_color="transparent"); controls_frame.grid(row=0, column=1, rowspan=4, padx=10)
        add_combo = ctk.CTkComboBox(controls_frame, values=list(all_inventory.keys()), state='readonly'); add_combo.pack(pady=5)
        qty_entry = ctk.CTkEntry(controls_frame, width=100, placeholder_text="Cantidad"); qty_entry.pack(pady=5)
        def add_ingredient():
            name, qty_str = add_combo.get(), qty_entry.get()
            if not name or not qty_str: return
            try:
                qty, (inv_id, unit) = float(qty_str), all_inventory[name]
                if str(inv_id) in ing_tree.get_children(): messagebox.showwarning("Atención", "Ese ingrediente ya está en la receta.", parent=dialog); return
                ing_tree.insert('', 'end', values=(name, f"{qty:g}", unit), iid=inv_id)
            except ValueError: messagebox.showerror("Error", "La cantidad debe ser un número.", parent=dialog)
        def remove_ingredient():
            if ing_tree.focus(): ing_tree.delete(ing_tree.focus())
        ctk.CTkButton(controls_frame, text="Añadir ->", command=add_ingredient).pack(pady=10)
        ctk.CTkButton(controls_frame, text="<- Quitar", command=remove_ingredient).pack(pady=5)
        def save_recipe():
            new_name, new_price_str = name_entry.get(), price_entry.get()
            
            # Validar nombre
            if not new_name.strip():
                messagebox.showerror("Error", "Debe ingresar un nombre para la receta.", parent=dialog)
                return
            
            # Validar precio
            try: 
                new_price = float(new_price_str)
                if new_price <= 0:
                    messagebox.showerror("Error", "El precio debe ser mayor a cero.", parent=dialog)
                    return
            except ValueError: 
                messagebox.showerror("Error", "El precio debe ser un número válido.", parent=dialog)
                return
            
            # Validar ingredientes
            new_ingredients = [{'inv_id': int(item_id), 'qty': float(ing_tree.item(item_id)['values'][1])} for item_id in ing_tree.get_children()]
            if not new_ingredients: 
                messagebox.showerror("Error", "La receta debe tener al menos un ingrediente.", parent=dialog)
                return
            
            conn = db.get_connection()
            cursor = conn.cursor()
            saved_recipe_id = recipe_id  # Guardar el ID original
            
            try:
                if recipe_id:
                    # Actualizar receta existente
                    cursor.execute("UPDATE recipes SET name=?, price=? WHERE id=?", (new_name, new_price, recipe_id))
                    cursor.execute("DELETE FROM recipe_ingredients WHERE recipe_id=?", (recipe_id,))
                    saved_recipe_id = recipe_id
                else:
                    # Crear nueva receta
                    cursor.execute("INSERT INTO recipes (name, price) VALUES (?, ?)", (new_name, new_price))
                    saved_recipe_id = cursor.lastrowid
                
                # Insertar ingredientes
                cursor.executemany(
                    "INSERT INTO recipe_ingredients (recipe_id, inventory_id, quantity) VALUES (?, ?, ?)",
                    [(saved_recipe_id, ing['inv_id'], ing['qty']) for ing in new_ingredients]
                )
                
                conn.commit()
                
                # Mensaje de confirmación
                accion = "actualizada" if recipe_id else "creada"
                messagebox.showinfo(
                    "Éxito", 
                    f"Receta '{new_name}' {accion} correctamente.\n\nID: {saved_recipe_id}\nPrecio: ${new_price:,.0f}\nIngredientes: {len(new_ingredients)}", 
                    parent=dialog
                )
                
                # Refrescar datos y cerrar diálogo
                self.main_app_refresh_callback()
                dialog.destroy()
                
            except sqlite3.IntegrityError as e:
                conn.rollback()
                messagebox.showerror("Error", f"Ya existe una receta con el nombre '{new_name}'.\n\nPor favor use un nombre diferente.", parent=dialog)
            except sqlite3.Error as e:
                conn.rollback()
                messagebox.showerror("Error de Base de Datos", f"Error al guardar la receta:\n{str(e)}", parent=dialog)
            except Exception as e:
                conn.rollback()
                messagebox.showerror("Error", f"Error inesperado:\n{str(e)}", parent=dialog)
            finally:
                conn.close()
        
        # Botón de guardar con texto apropiado
        boton_texto = "Actualizar Receta" if recipe_id else "Guardar Receta"
        ctk.CTkButton(
            dialog, 
            text=boton_texto, 
            command=save_recipe, 
            height=45,
            font=("Arial", 14, "bold"),
            fg_color="green",
            hover_color="darkgreen"
        ).pack(pady=10, padx=10, fill='x')


    def eliminar_receta(self):
        """Método obsoleto - eliminado en nueva versión del dashboard"""
        messagebox.showinfo("Información", "Use 'Ver Recetas' y seleccione la receta para eliminar.")

    def limpiar_datos_pruebas(self):
        """Limpia todos los movimientos de inventario y ventas para pruebas"""
        # Confirmación de seguridad
        if not messagebox.askyesno("⚠️ CONFIRMACIÓN CRÍTICA", 
                                  "¿Estás seguro de que quieres LIMPIAR TODOS los datos?\n\n"
                                  "Esto eliminará:\n"
                                  "• Todas las ventas registradas\n"
                                  "• Todos los movimientos de inventario\n"
                                  "• Reseteará el stock a 0\n\n"
                                  "Esta acción NO se puede deshacer!"):
            return
        
        # Segunda confirmación
        if not messagebox.askyesno("🚨 ÚLTIMA CONFIRMACIÓN", 
                                  "¿REALMENTE quieres continuar?\n\n"
                                  "Todos los datos de ventas e inventario serán PERDIDOS permanentemente."):
            return
        
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Limpiar tabla de ventas
            cursor.execute("DELETE FROM sales_log")
            ventas_eliminadas = cursor.rowcount
            
            # Resetear stock de inventario a 0
            cursor.execute("UPDATE inventory SET stock = 0")
            productos_reseteados = cursor.rowcount
            
            # Confirmar cambios
            conn.commit()
            conn.close()
            
            # Mostrar resultado
            messagebox.showinfo("✅ Limpieza Completada", 
                              f"Datos limpiados exitosamente:\n\n"
                              f"• {ventas_eliminadas} ventas eliminadas\n"
                              f"• {productos_reseteados} productos con stock reseteado\n\n"
                              f"El sistema está listo para nuevas pruebas.")
            
            # Refrescar todos los datos
            self.main_app_refresh_callback()
            
        except Exception as e:
            messagebox.showerror("❌ Error", f"Error al limpiar los datos:\n{str(e)}")

    def abrir_config_porciones(self):
        """Abre la ventana de configuración de porciones y precios para el armador de rolls"""
        def callback_porciones(cambios):
            """Callback para actualizar las porciones y precios en el sistema principal"""
            if cambios:
                # Actualizar precios en la app principal
                if 'precios' in cambios and cambios['precios']:
                    # Obtener referencia a la app principal
                    from app import HandRollPOSApp
                    # Recargar precios
                    for widget in self.master.winfo_children():
                        if isinstance(widget, ctk.CTkToplevel):
                            continue
                        # Buscar el root (HandRollPOSApp)
                        root = self.winfo_toplevel()
                        if hasattr(root, 'tabla_precios_personalizados') and hasattr(root, 'load_precios_personalizados'):
                            root.tabla_precios_personalizados = root.load_precios_personalizados()
                            break
                
                # Refrescar datos si es necesario
                self.main_app_refresh_callback()
        
        ConfigPorcionesDialog(self, callback_porciones)
    
    def abrir_config_impresoras(self):
        """Abre la ventana de configuración de impresoras"""
        def callback_impresoras():
            """Callback para actualizar la configuración de impresoras"""
            messagebox.showinfo("Configuración Actualizada", 
                              "La configuración de impresoras ha sido actualizada correctamente.")
            # Refrescar datos si es necesario
            self.main_app_refresh_callback()
        
        PrinterConfigDialog(self, callback_impresoras)
    
    def abrir_config_telegram(self):
        """Abre la ventana de configuración del bot de Telegram"""
        TelegramConfigDialog(self)
    
    def abrir_dialogo_agregar_stock(self):
        """Abre el diálogo para agregar stock a productos del inventario"""
        try:
            dialog = AgregarStockDialog(self, callback=self.cargar_datos_admin)
            dialog.focus()
        except Exception as e:
            messagebox.showerror("Error", f"Error al abrir diálogo de agregar stock: {str(e)}")
    
    def abrir_gestion_clientes(self):
        """Abre la ventana de gestión de clientes"""
        from ui_clients import ClientsManagerDialog
        ClientsManagerDialog(self)
    
    def abrir_gestion_usuarios(self):
        """Abre la ventana de gestión de usuarios"""
        from ui_users import UsersManagerDialog
        UsersManagerDialog(self, self.current_user)


# ==================== DIÁLOGOS DE VISUALIZACIÓN ====================

class InventarioViewDialog(ctk.CTkToplevel):
    """Diálogo para ver el inventario completo (responsive)"""
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Ver Inventario Completo")
        
        # Tamaño responsive
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = min(int(screen_width * 0.75), 950)
        window_height = min(int(screen_height * 0.70), 550)
        
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        # Título
        ctk.CTkLabel(self, text="📦 Inventario Completo", font=("Arial", 24, "bold")).pack(pady=20)
        
        # Frame para la tabla
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Treeview
        cols = ('id', 'nombre', 'categoria', 'stock', 'unidad', 'precio')
        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings')
        self.tree.heading('id', text='ID')
        self.tree.column('id', width=50)
        self.tree.heading('nombre', text='Nombre')
        self.tree.column('nombre', width=250)
        self.tree.heading('categoria', text='Categoría')
        self.tree.column('categoria', width=120)
        self.tree.heading('stock', text='Stock')
        self.tree.column('stock', width=100, anchor="center")
        self.tree.heading('unidad', text='Unidad')
        self.tree.column('unidad', width=80, anchor="center")
        self.tree.heading('precio', text='Precio Venta')
        self.tree.column('precio', width=120, anchor="e")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))
        
        # Botón cerrar
        ctk.CTkButton(self, text="Cerrar", command=self.destroy, height=40, width=200).pack(pady=(0, 20))
    
    def load_data(self):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, category, stock, unit, price FROM inventory ORDER BY category, name")
        for row in cursor.fetchall():
            id, name, category, stock, unit, price = row
            price_str = f"${price:,.0f}" if price is not None else "N/A"
            self.tree.insert('', 'end', values=(id, name, category or "N/A", f"{stock:g}", unit, price_str))
        conn.close()


class RecetasViewDialog(ctk.CTkToplevel):
    """Diálogo para ver las recetas completas (responsive)"""
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Ver Recetas Completas")
        
        # Tamaño responsive
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = min(int(screen_width * 0.70), 850)
        window_height = min(int(screen_height * 0.70), 550)
        
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        # Título
        ctk.CTkLabel(self, text="🍱 Recetas Completas", font=("Arial", 24, "bold")).pack(pady=20)
        
        # Frame para la tabla
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Treeview
        cols = ('id', 'nombre', 'precio', 'ingredientes')
        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings')
        self.tree.heading('id', text='ID')
        self.tree.column('id', width=50)
        self.tree.heading('nombre', text='Nombre')
        self.tree.column('nombre', width=250)
        self.tree.heading('precio', text='Precio')
        self.tree.column('precio', width=120, anchor="e")
        self.tree.heading('ingredientes', text='# Ingredientes')
        self.tree.column('ingredientes', width=120, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))
        
        # Botón cerrar
        ctk.CTkButton(self, text="Cerrar", command=self.destroy, height=40, width=200).pack(pady=(0, 20))
    
    def load_data(self):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, price FROM recipes ORDER BY name")
        for row in cursor.fetchall():
            id, name, price = row
            # Contar ingredientes
            cursor.execute("SELECT COUNT(*) FROM recipe_ingredients WHERE recipe_id=?", (id,))
            num_ingredients = cursor.fetchone()[0]
            self.tree.insert('', 'end', values=(id, name, f"${price:,.0f}", num_ingredients))
        conn.close()


class SeleccionarProductoDialog(ctk.CTkToplevel):
    """Diálogo para seleccionar un producto para editar (responsive)"""
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.title("Seleccionar Producto para Editar")
        
        # Tamaño responsive
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = min(int(screen_width * 0.60), 750)
        window_height = min(int(screen_height * 0.60), 470)
        
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        # Título
        ctk.CTkLabel(self, text="Seleccionar Producto", font=("Arial", 20, "bold")).pack(pady=20)
        
        # Frame para la tabla
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Treeview
        cols = ('id', 'nombre', 'categoria', 'stock')
        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings')
        self.tree.heading('id', text='ID')
        self.tree.column('id', width=50)
        self.tree.heading('nombre', text='Nombre')
        self.tree.column('nombre', width=300)
        self.tree.heading('categoria', text='Categoría')
        self.tree.column('categoria', width=150)
        self.tree.heading('stock', text='Stock')
        self.tree.column('stock', width=100, anchor="center")
        
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind("<Double-1>", lambda e: self.select_product())
        
        # Botones
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=(0, 20))
        
        ctk.CTkButton(btn_frame, text="Editar", command=self.select_product, 
                     height=40, width=150).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Cancelar", command=self.destroy, 
                     height=40, width=150, fg_color="gray").pack(side="left", padx=5)
    
    def load_data(self):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, category, stock FROM inventory ORDER BY name")
        for row in cursor.fetchall():
            self.tree.insert('', 'end', values=row)
        conn.close()
    
    def select_product(self):
        selection = self.tree.focus()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un producto.", parent=self)
            return
        
        product_id = self.tree.item(selection)['values'][0]
        self.destroy()
        self.callback(product_id)


class SeleccionarRecetaDialog(ctk.CTkToplevel):
    """Diálogo para seleccionar una receta para editar (responsive)"""
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.title("Seleccionar Receta para Editar")
        
        # Tamaño responsive
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = min(int(screen_width * 0.55), 660)
        window_height = min(int(screen_height * 0.60), 470)
        
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        # Título
        ctk.CTkLabel(self, text="Seleccionar Receta", font=("Arial", 20, "bold")).pack(pady=20)
        
        # Frame para la tabla
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Treeview
        cols = ('id', 'nombre', 'precio')
        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings')
        self.tree.heading('id', text='ID')
        self.tree.column('id', width=50)
        self.tree.heading('nombre', text='Nombre')
        self.tree.column('nombre', width=400)
        self.tree.heading('precio', text='Precio')
        self.tree.column('precio', width=150, anchor="e")
        
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind("<Double-1>", lambda e: self.select_recipe())
        
        # Botones
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=(0, 20))
        
        ctk.CTkButton(btn_frame, text="Editar", command=self.select_recipe, 
                     height=40, width=150).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Cancelar", command=self.destroy, 
                     height=40, width=150, fg_color="gray").pack(side="left", padx=5)
    
    def load_data(self):
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, price FROM recipes ORDER BY name")
        for row in cursor.fetchall():
            id, name, price = row
            self.tree.insert('', 'end', values=(id, name, f"${price:,.0f}"))
        conn.close()
    
    def select_recipe(self):
        selection = self.tree.focus()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una receta.", parent=self)
            return
        
        recipe_id = self.tree.item(selection)['values'][0]
        self.destroy()
        self.callback(recipe_id)


# ==================== DIÁLOGO DE CONFIGURACIÓN DE TELEGRAM ====================

class TelegramConfigDialog(ctk.CTkToplevel):
    """Diálogo para configurar el bot de Telegram (responsive)"""
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Configuración de Bot de Telegram")
        
        # Tamaño responsive
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = min(int(screen_width * 0.55), 660)
        window_height = min(int(screen_height * 0.65), 550)
        
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.bot = telegram_utils.get_telegram_bot()
        
        self.create_widgets()
        self.load_config()
    
    def create_widgets(self):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title = ctk.CTkLabel(
            main_frame, 
            text="📱 Configuración de Bot de Telegram", 
            font=("Arial", 22, "bold")
        )
        title.pack(pady=(0, 20))
        
        # Descripción
        desc_frame = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=10)
        desc_frame.pack(fill="x", pady=(0, 20))
        
        desc_text = """
ℹ️  Para configurar el bot de Telegram:

1. Crear un bot con @BotFather en Telegram
2. Copiar el TOKEN del bot
3. Agregar el bot a un canal o grupo
4. Obtener el CHAT ID del canal/grupo
   (Puedes usar @userinfobot para obtener tu Chat ID personal)
        """.strip()
        
        desc_label = ctk.CTkLabel(
            desc_frame, 
            text=desc_text,
            font=("Arial", 11),
            justify="left",
            anchor="w"
        )
        desc_label.pack(padx=15, pady=15)
        
        # Formulario
        form_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        form_frame.pack(fill="x", pady=(0, 20))
        
        # Bot Token
        ctk.CTkLabel(
            form_frame, 
            text="🔑 Bot Token:", 
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.token_entry = ctk.CTkEntry(
            form_frame, 
            placeholder_text="123456789:ABCdefGHIjklMNOpqrsTUVwxyz",
            height=40
        )
        self.token_entry.pack(fill="x", pady=(0, 15))
        
        # Chat ID
        ctk.CTkLabel(
            form_frame, 
            text="💬 Chat ID:", 
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.chat_id_entry = ctk.CTkEntry(
            form_frame, 
            placeholder_text="-1001234567890 o 123456789",
            height=40
        )
        self.chat_id_entry.pack(fill="x", pady=(0, 20))
        
        # Estado de conexión
        self.status_frame = ctk.CTkFrame(main_frame, fg_color="#1a472a", corner_radius=10)
        self.status_frame.pack(fill="x", pady=(0, 20))
        
        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="⚠️ Bot no configurado",
            font=("Arial", 12),
            text_color="white"
        )
        self.status_label.pack(pady=10)
        
        # Botones
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.pack(fill="x")
        
        ctk.CTkButton(
            buttons_frame,
            text="🧪 Probar Conexión",
            command=self.test_connection,
            font=("Arial", 13),
            height=40,
            fg_color="#0088cc",
            hover_color="#006699"
        ).pack(side="left", expand=True, padx=5)
        
        ctk.CTkButton(
            buttons_frame,
            text="💾 Guardar",
            command=self.save_config,
            font=("Arial", 13, "bold"),
            height=40,
            fg_color="green",
            hover_color="darkgreen"
        ).pack(side="left", expand=True, padx=5)
        
        ctk.CTkButton(
            buttons_frame,
            text="❌ Cancelar",
            command=self.destroy,
            font=("Arial", 13),
            height=40,
            fg_color="gray",
            hover_color="darkgray"
        ).pack(side="left", expand=True, padx=5)
    
    def load_config(self):
        """Carga la configuración actual del bot"""
        if self.bot.bot_token:
            self.token_entry.insert(0, self.bot.bot_token)
        
        if self.bot.chat_id:
            self.chat_id_entry.insert(0, self.bot.chat_id)
        
        # Actualizar estado
        if self.bot.is_configured():
            self.status_label.configure(
                text="✅ Bot configurado",
            )
            self.status_frame.configure(fg_color="#1a472a")
        else:
            self.status_label.configure(
                text="⚠️ Bot no configurado"
            )
            self.status_frame.configure(fg_color="#7a4419")
    
    def test_connection(self):
        """Prueba la conexión con el bot de Telegram"""
        token = self.token_entry.get().strip()
        chat_id = self.chat_id_entry.get().strip()
        
        if not token or not chat_id:
            messagebox.showwarning(
                "Campos Vacíos",
                "Por favor ingrese el Token y Chat ID antes de probar.",
                parent=self
            )
            return
        
        # Guardar temporalmente para probar
        temp_bot = telegram_utils.TelegramBot()
        temp_bot.bot_token = token
        temp_bot.chat_id = chat_id
        
        success, message = temp_bot.test_connection()
        
        if success:
            self.status_label.configure(text=message)
            self.status_frame.configure(fg_color="#1a472a")
            
            # Enviar mensaje de prueba
            test_success, test_msg = temp_bot.send_message(
                "🎉 *Conexión Exitosa*\n\nEl bot de TurinSystem POS está configurado correctamente."
            )
            
            if test_success:
                messagebox.showinfo(
                    "✅ Éxito",
                    f"{message}\n\nSe envió un mensaje de prueba al chat.",
                    parent=self
                )
            else:
                messagebox.showwarning(
                    "⚠️ Advertencia",
                    f"{message}\n\nPero no se pudo enviar mensaje al chat:\n{test_msg}",
                    parent=self
                )
        else:
            self.status_label.configure(text=message)
            self.status_frame.configure(fg_color="#7a1919")
            messagebox.showerror("❌ Error", message, parent=self)
    
    def save_config(self):
        """Guarda la configuración del bot"""
        token = self.token_entry.get().strip()
        chat_id = self.chat_id_entry.get().strip()
        
        if not token or not chat_id:
            messagebox.showwarning(
                "Campos Vacíos",
                "Por favor ingrese el Token y Chat ID antes de guardar.",
                parent=self
            )
            return
        
        # Guardar en la base de datos
        success = telegram_utils.save_telegram_config(token, chat_id)
        
        if success:
            messagebox.showinfo(
                "✅ Guardado",
                "La configuración del bot de Telegram ha sido guardada correctamente.",
                parent=self
            )
            self.destroy()
        else:
            messagebox.showerror(
                "❌ Error",
                "No se pudo guardar la configuración. Intente nuevamente.",
                parent=self
            )