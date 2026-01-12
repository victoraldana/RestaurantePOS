# app.py
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import sqlite3
import database as db
from ui_pos_tab import PosTab
from ui_reports_tab import ReportsTab
from ui_admin_tab import AdminTab
from ui_cuentas_tab import CuentasTab
from dialogs import PaymentDialog
from ui_arma_tu_roll import ArmaTuRollWizard
from ui_login import LoginDialog

class HandRollPOSApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Punto de Venta - HandRolls")
        
        # Ajustar ventana para adaptarse a pantallas desde 1280x768
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # Calcular tamaño óptimo (95% de la pantalla o máximo 1400x900)
        window_width = min(int(screen_width * 0.95), 1400)
        window_height = min(int(screen_height * 0.92), 900)
        
        # Asegurar mínimo de 1200x720 para funcionalidad correcta
        window_width = max(window_width, 1200)
        window_height = max(window_height, 720)
        
        self.geometry(f"{window_width}x{window_height}")
        
        # Centrar ventana
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        ctk.set_appearance_mode("dark"); ctk.set_default_color_theme("dark-blue")
        
        db.setup_database()
        
        # Variables de usuario
        self.current_user = None
        self.client_selected = None  # Cliente seleccionado para la venta
        
        self.opciones_personalizadas = self.load_arma_tu_roll_options()
        self.pasos_seleccion = list(self.opciones_personalizadas.keys())
        
        # Cargar precios de rolls personalizados desde la configuración
        self.tabla_precios_personalizados = self.load_precios_personalizados()
        
        self.pedido_actual = {}
        
        # Ocultar ventana principal hasta autenticarse
        self.withdraw()
        
        # Mostrar login
        self.after(100, self.show_login)
    
    def show_login(self):
        """Muestra el diálogo de login"""
        LoginDialog(self, self.on_login_success)
    
    def on_login_success(self, user_data):
        """Callback cuando el login es exitoso"""
        self.current_user = user_data
        self.deiconify()  # Mostrar ventana principal
        self.crear_widgets_principales()
        self.reports_tab.actualizar_reportes_con_fecha()

    def load_arma_tu_roll_options(self):
        conn = db.get_connection(); cursor = conn.cursor(); options = {}
        categories_map = {"PROTEÍNA": "Proteina", "VEGETAL": "Vegetal", "QUESO": "Queso", "ENVOLTURA": "Envoltura"}
        for ui_cat, db_cat in categories_map.items():
            cursor.execute("SELECT name FROM inventory WHERE category=?", (db_cat,))
            options[ui_cat] = ["Omitir"] + [row[0] for row in cursor.fetchall()]
        conn.close(); return options
    
    def load_precios_personalizados(self):
        """Carga los precios de rolls personalizados desde la configuración"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Precios por defecto
        precios_default = {
            10: 3500, 20: 6000, 30: 9000, 40: 11500, 50: 15000,
            60: 17000, 80: 20000, 100: 25000, 120: 30000
        }
        
        # Cargar precios guardados de la configuración
        cursor.execute("SELECT clave, valor FROM configuracion WHERE clave LIKE 'precio_piezas_%'")
        precios_guardados = {}
        for clave, valor in cursor.fetchall():
            try:
                piezas = int(clave.replace('precio_piezas_', ''))
                precios_guardados[piezas] = float(valor)
            except:
                continue
        
        conn.close()
        
        # Combinar: usar precios guardados si existen, sino los por defecto
        return {**precios_default, **precios_guardados}

    def crear_widgets_principales(self):
        # Barra superior con información de usuario
        top_bar = ctk.CTkFrame(self, height=50, fg_color="gray20")
        top_bar.pack(fill="x", padx=10, pady=(10, 0))
        top_bar.pack_propagate(False)
        
        # Usuario actual
        user_label = ctk.CTkLabel(
            top_bar,
            text=f"👤 Usuario: {self.current_user['username']} ({self.current_user['role'].capitalize()})",
            font=("Arial", 14, "bold"),
            text_color="cyan"
        )
        user_label.pack(side="left", padx=20)
        
        # Botón de cerrar sesión
        logout_btn = ctk.CTkButton(
            top_bar,
            text="🚪 Cerrar Sesión",
            command=self.logout,
            width=130,
            height=35,
            fg_color="red",
            hover_color="darkred"
        )
        logout_btn.pack(side="right", padx=10)
        
        # Tabs según rol
        self.tab_view = ctk.CTkTabview(self, anchor="nw")
        self.tab_view.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Todos tienen acceso a Punto de Venta y Reportes
        self.tab_view.add("Punto de Venta")
        self.tab_view.add("Reportes")
        
        # Solo administrador tiene acceso a Administración
        if self.current_user['role'] == 'administrador':
            self.tab_view.add("Administración")
        
        app_callbacks = {
            'agregar_al_pedido': self.agregar_al_pedido,
            'modificar_cantidad': self.modificar_cantidad,
            'procesar_pago': self.procesar_pago,
            'limpiar_pedido': self.limpiar_pedido,
            'iniciar_arma_tu_roll': self.iniciar_asistente_arma_tu_roll,
            'refresh_all': self.refresh_all_data,
            'select_client': self.select_client
        }
        
        self.pos_tab = PosTab(self.tab_view.tab("Punto de Venta"), app_callbacks)
        self.pos_tab.pack(expand=True, fill="both")
        
        self.reports_tab = ReportsTab(self.tab_view.tab("Reportes"))
        self.reports_tab.pack(expand=True, fill="both")
        
        # Pestaña de Cuentas por Cobrar y Gastos (disponible para cajero y administrador)
        self.tab_view.add("Cuentas y Gastos")
        self.cuentas_tab = CuentasTab(self.tab_view.tab("Cuentas y Gastos"), self.current_user)
        self.cuentas_tab.pack(expand=True, fill="both")
        
        if self.current_user['role'] == 'administrador':
            self.admin_tab = AdminTab(self.tab_view.tab("Administración"), app_callbacks, self.current_user)
            self.admin_tab.pack(expand=True, fill="both")
    
    def logout(self):
        """Cierra la sesión actual"""
        if messagebox.askyesno("Cerrar Sesión", "¿Está seguro de que desea cerrar sesión?"):
            # Limpiar pedido actual
            self.pedido_actual.clear()
            self.client_selected = None
            
            # Destruir widgets actuales
            for widget in self.winfo_children():
                widget.destroy()
            
            # Ocultar ventana
            self.withdraw()
            
            # Mostrar login nuevamente
            self.after(100, self.show_login)
    
    def select_client(self):
        """Abre diálogo para seleccionar cliente"""
        from ui_clients import ClientSelectorDialog
        ClientSelectorDialog(self, self.on_client_selected)

    def refresh_all_data(self):
        if hasattr(self, 'admin_tab') and self.admin_tab:
            self.admin_tab.cargar_datos_admin()
        self.pos_tab.cargar_productos_pos()
        self.reports_tab.actualizar_reportes_con_fecha()
        self.opciones_personalizadas = self.load_arma_tu_roll_options()

    def agregar_al_pedido(self, producto):
        key = (producto['type'], producto.get('id', producto['name']))
        if key in self.pedido_actual: self.pedido_actual[key]['qty'] += 1
        else: self.pedido_actual[key] = {**producto, 'qty': 1}
        self.pos_tab.actualizar_vista_pedido(self.pedido_actual)

    def modificar_cantidad(self, cambio):
        iid = self.pos_tab.pedido_tree.focus()
        if not iid: return
        p_type, p_id_str = iid.split("_", 1)
        p_id = int(p_id_str) if p_type != 'custom' else p_id_str
        key = (p_type, p_id)
        if key in self.pedido_actual:
            self.pedido_actual[key]['qty'] += cambio
            if self.pedido_actual[key]['qty'] <= 0: del self.pedido_actual[key]
        self.pos_tab.actualizar_vista_pedido(self.pedido_actual)

    def limpiar_pedido(self):
        if messagebox.askyesno("Confirmar", "¿Limpiar el pedido?"):
            self.pedido_actual.clear()
            self.pos_tab.actualizar_vista_pedido(self.pedido_actual)

    def procesar_pago(self):
        if not self.pedido_actual: messagebox.showerror("Error", "No hay items en el pedido."); return
        total_pedido = sum(item['price'] * item['qty'] for item in self.pedido_actual.values())
        PaymentDialog(self, total_pedido, self._finalizar_venta, self.client_selected)

    def on_client_selected(self, client_id, client_name):
        """Callback cuando se selecciona un cliente"""
        self.client_selected = {'id': client_id, 'name': client_name}
        self.pos_tab.update_client_display(client_name)
    
    def _finalizar_venta(self, pagos, comentario):
        conn = db.get_connection(); cursor = conn.cursor()
        now = datetime.now()
        payment_str = ", ".join([f"{p['method']}: ${p['amount']:,.0f}" for p in pagos])
        
        # IDs para foreign keys
        user_id = self.current_user['id']
        client_id = self.client_selected['id'] if self.client_selected else None
        
        for key, item in self.pedido_actual.items():
            prod_type, _ = key; qty_vendida = item['qty']
            cursor.execute("INSERT INTO sales_log (product_type, product_id, product_name, quantity, sale_price, timestamp, payment_methods, comment, user_id, client_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                           (prod_type, item.get('id', -1), item['name'], qty_vendida, item['price'], now, payment_str, comentario, user_id, client_id))
            
            if prod_type == 'recipe':
                cursor.execute("SELECT inventory_id, quantity FROM recipe_ingredients WHERE recipe_id=?", (item['id'],))
                for inv_id, qty_per_unit in cursor.fetchall():
                    cursor.execute("UPDATE inventory SET stock = stock - ? WHERE id=?", (qty_per_unit * qty_vendida, inv_id))
            elif prod_type == 'inventory':
                 cursor.execute("UPDATE inventory SET stock = stock - ? WHERE id=?", (qty_vendida, item['id']))
            elif prod_type == 'custom':
                # Obtener la cantidad total de piezas del producto personalizado
                piezas_totales = item.get('piezas_totales', 10)  # Por defecto 10 si no se especifica
                num_grupos = item.get('num_grupos', 1)  # Por defecto 1 si no se especifica
                
                # Para ingredientes diferentes, cada grupo de 10 piezas usa las porciones completas
                # Para ingredientes iguales, se calcula proporcionalmente
                if num_grupos > 1:
                    # Ingredientes diferentes: cada grupo usa porciones completas
                    multiplicador = num_grupos
                else:
                    # Ingredientes iguales: calcular proporcionalmente
                    multiplicador = piezas_totales / 10
                
                for ing_name in item['ingredients']:
                    # Obtener porción personalizada de la base de datos (por 10 piezas)
                    cursor.execute("""
                        SELECT COALESCE(p.portion_size, 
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
                    qty_per_10_piezas = result[0] if result else 20
                    
                    # Calcular cantidad total: porción por 10 piezas × multiplicador × cantidad de combos
                    qty_total = qty_per_10_piezas * multiplicador * item['qty']
                    
                    cursor.execute("UPDATE inventory SET stock = stock - ? WHERE name=?", (qty_total, ing_name))
        
        conn.commit(); conn.close()
        
        # Verificar si hay pagos a crédito y registrarlos
        credito_total = sum(p['amount'] for p in pagos if p['method'] == 'Crédito')
        if credito_total > 0 and client_id:
            db.add_cuenta_por_cobrar(client_id, credito_total, now.strftime('%Y-%m-%d %H:%M:%S'), payment_str, comentario)
        
        # Imprimir recibo y comanda
        self._imprimir_documentos_venta(pagos, comentario)
        
        messagebox.showinfo("Éxito", "Venta finalizada.")
        self.pedido_actual.clear()
        self.client_selected = None
        self.pos_tab.actualizar_vista_pedido(self.pedido_actual)
        self.pos_tab.update_client_display(None)
        self.refresh_all_data()

    def _imprimir_documentos_venta(self, pagos, comentario):
        """Imprime el recibo y la comanda después de finalizar la venta"""
        try:
            from printing import print_receipt, print_kitchen_order
            
            # Crear datos de la venta para impresión
            sale_details = {
                'id_venta': self._get_next_sale_id(),
                'cliente': self.client_selected['name'] if self.client_selected else 'Consumidor Final',
                'comentarios': comentario or 'Ninguno',
                'detalle': [],
                'total': sum(item['price'] * item['qty'] for item in self.pedido_actual.values()),
                'pagos': pagos
            }
            
            # Convertir pedido actual al formato esperado por las funciones de impresión
            for key, item in self.pedido_actual.items():
                producto_data = {
                    'nombre': item['name'],
                    'cantidad': item['qty'],
                    'precio_unitario': item['price'],
                    'total': item['price'] * item['qty']
                }
                
                # Agregar datos personalizados si es un roll personalizado
                if item.get('type') == 'custom' and item.get('custom_data'):
                    producto_data['custom_data'] = item['custom_data']
                
                # Agregar receta si es un producto regular
                if item.get('type') == 'recipe':
                    producto_data['receta'] = self._get_recipe_details(item['id'])
                
                sale_details['detalle'].append(producto_data)
            
            # Obtener configuración de impresoras
            config = {
                'cash_register_printer': db.get_config_value('impresora_caja', 'Microsoft Print to PDF'),
                'kitchen_printer': db.get_config_value('impresora_cocina', 'Microsoft Print to PDF')
            }
            
            # Imprimir documentos
            print_receipt(sale_details, config)
            print_kitchen_order(sale_details, config)
            
        except Exception as e:
            print(f"Error al imprimir documentos: {e}")
            messagebox.showwarning("Advertencia", f"La venta se completó pero hubo un error al imprimir:\n{str(e)}")
    
    def _get_next_sale_id(self):
        """Obtiene el siguiente ID de venta"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT MAX(id) FROM sales_log")
            result = cursor.fetchone()
            conn.close()
            return (result[0] or 0) + 1
        except:
            return 1
    
    def _get_recipe_details(self, recipe_id):
        """Obtiene los detalles de una receta"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT i.name, ri.quantity, i.unit 
                FROM recipe_ingredients ri 
                JOIN inventory i ON ri.inventory_id = i.id 
                WHERE ri.recipe_id = ?
            """, (recipe_id,))
            
            recipe_details = []
            for name, quantity, unit in cursor.fetchall():
                recipe_details.append({
                    'nombre': name,
                    'cantidad': quantity,
                    'unidad': unit
                })
            
            conn.close()
            return recipe_details
        except:
            return []

    def iniciar_asistente_arma_tu_roll(self):
        ArmaTuRollWizard(self, self.agregar_al_pedido)

if __name__ == "__main__":
    app = HandRollPOSApp()
    app.mainloop()