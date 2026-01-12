# ui_cuentas_tab.py
import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from tkcalendar import DateEntry
import database as db
import telegram_utils

class CuentasTab(ctk.CTkFrame):
    def __init__(self, master, current_user):
        super().__init__(master, fg_color="transparent")
        self.current_user = current_user
        
        tab_view = ctk.CTkTabview(self, anchor="nw")
        tab_view.pack(expand=True, fill="both", padx=5, pady=5)
        tab_view.add("Cuentas por Cobrar")
        tab_view.add("Gastos")
        
        self._crear_tab_cuentas(tab_view.tab("Cuentas por Cobrar"))
        self._crear_tab_gastos(tab_view.tab("Gastos"))
    
    # ==================== TAB DE CUENTAS POR COBRAR ====================
    
    def _crear_tab_cuentas(self, tab):
        """Crea la interfaz para gestionar cuentas por cobrar (compacta)"""
        # Título (más compacto)
        header_frame = ctk.CTkFrame(tab, fg_color="transparent")
        header_frame.pack(fill="x", padx=8, pady=8)
        
        ctk.CTkLabel(
            header_frame, 
            text="📋 Cuentas por Cobrar", 
            font=("Arial", 16, "bold")
        ).pack(side="left")
        
        # Filtro por estado (más compacto)
        filter_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        filter_frame.pack(side="right")
        
        ctk.CTkLabel(filter_frame, text="Filtrar:", font=("Arial", 10)).pack(side="left", padx=(0, 4))
        
        self.estado_var = ctk.StringVar(value="pendiente")
        self.estado_combo = ctk.CTkComboBox(
            filter_frame,
            values=["Todos", "pendiente", "parcial", "pagado"],
            command=self._filtrar_cuentas,
            variable=self.estado_var,
            width=130,
            height=28,
            font=("Arial", 10)
        )
        self.estado_combo.pack(side="left", padx=4)
        
        ctk.CTkButton(
            filter_frame,
            text="🔄 Actualizar",
            command=self.cargar_cuentas,
            width=100,
            height=28,
            font=("Arial", 10),
            fg_color="#1E88E5",
            hover_color="#1565C0"
        ).pack(side="left", padx=4)
        
        # Tarjetas de resumen (más compactas)
        summary_frame = ctk.CTkFrame(tab)
        summary_frame.pack(fill="x", padx=8, pady=(0, 8))
        summary_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        self.total_pendiente_card = self._crear_tarjeta_resumen(
            summary_frame,
            "💰 TOTAL PENDIENTE",
            "$0",
            "red"
        )
        self.total_pendiente_card.grid(row=0, column=0, padx=4, pady=6, sticky="ew")
        
        self.num_cuentas_card = self._crear_tarjeta_resumen(
            summary_frame,
            "📊 CUENTAS ACTIVAS",
            "0",
            "orange"
        )
        self.num_cuentas_card.grid(row=0, column=1, padx=4, pady=6, sticky="ew")
        
        self.total_recuperado_card = self._crear_tarjeta_resumen(
            summary_frame,
            "✅ RECUPERADO",
            "$0",
            "green"
        )
        self.total_recuperado_card.grid(row=0, column=2, padx=4, pady=6, sticky="ew")
        
        # Tabla de cuentas (más compacta)
        table_frame = ctk.CTkFrame(tab)
        table_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        
        cols = ('id', 'cliente', 'monto', 'saldo', 'fecha', 'estado')
        self.cuentas_tree = ttk.Treeview(table_frame, columns=cols, show='headings')
        self.cuentas_tree.heading('id', text='ID')
        self.cuentas_tree.column('id', width=45, minwidth=40, anchor="center")
        self.cuentas_tree.heading('cliente', text='Cliente')
        self.cuentas_tree.column('cliente', width=180, minwidth=150)
        self.cuentas_tree.heading('monto', text='Monto Original')
        self.cuentas_tree.column('monto', width=110, minwidth=90, anchor="e")
        self.cuentas_tree.heading('saldo', text='Saldo Pendiente')
        self.cuentas_tree.column('saldo', width=110, minwidth=90, anchor="e")
        self.cuentas_tree.heading('fecha', text='Fecha')
        self.cuentas_tree.column('fecha', width=140, minwidth=120, anchor="center")
        self.cuentas_tree.heading('estado', text='Estado')
        self.cuentas_tree.column('estado', width=100, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.cuentas_tree.yview)
        self.cuentas_tree.configure(yscrollcommand=scrollbar.set)
        
        self.cuentas_tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))
        
        # Botones de acción
        button_frame = ctk.CTkFrame(tab, fg_color="transparent")
        button_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        ctk.CTkButton(
            button_frame,
            text="💵 Registrar Pago",
            command=self.registrar_pago,
            height=40,
            fg_color="green",
            hover_color="darkgreen",
            font=("Arial", 13, "bold")
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            button_frame,
            text="📋 Ver Historial de Pagos",
            command=self.ver_historial_pagos,
            height=40,
            fg_color="#1E88E5",
            hover_color="#1565C0",
            font=("Arial", 13, "bold")
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        # Cargar datos iniciales
        self.cargar_cuentas()
    
    def _crear_tarjeta_resumen(self, parent, titulo, valor, color):
        """Crea una tarjeta de resumen (compacta)"""
        card = ctk.CTkFrame(parent, fg_color=color, corner_radius=8)
        
        ctk.CTkLabel(
            card,
            text=titulo,
            font=("Arial", 10, "bold"),
            text_color="white"
        ).pack(pady=(6, 3))
        
        valor_label = ctk.CTkLabel(
            card,
            text=valor,
            font=("Arial", 16, "bold"),
            text_color="white"
        )
        valor_label.pack(pady=(0, 6))
        
        card.valor_label = valor_label
        return card
    
    def _filtrar_cuentas(self, choice=None):
        """Filtra las cuentas por estado"""
        self.cargar_cuentas()
    
    def cargar_cuentas(self):
        """Carga las cuentas por cobrar desde la base de datos"""
        # Limpiar tabla
        for i in self.cuentas_tree.get_children():
            self.cuentas_tree.delete(i)
        
        # Obtener filtro
        estado_filtro = self.estado_var.get()
        if estado_filtro == "Todos":
            estado_filtro = None
        
        # Cargar cuentas
        cuentas = db.get_cuentas_por_cobrar(estado_filtro)
        
        total_pendiente = 0
        total_recuperado = 0
        num_cuentas_activas = 0
        
        for cuenta in cuentas:
            id, client_id, client_name, monto, saldo, fecha, estado, comentario = cuenta
            
            # Tags para colores
            tag = ""
            if estado == "pendiente":
                tag = "pendiente"
                num_cuentas_activas += 1
            elif estado == "parcial":
                tag = "parcial"
                num_cuentas_activas += 1
            elif estado == "pagado":
                tag = "pagado"
            
            total_pendiente += saldo
            total_recuperado += (monto - saldo)
            
            self.cuentas_tree.insert(
                '',
                'end',
                values=(
                    id,
                    client_name,
                    f"${monto:,.0f}",
                    f"${saldo:,.0f}",
                    fecha,
                    estado.upper()
                ),
                tags=(tag,)
            )
        
        # Configurar colores de tags
        self.cuentas_tree.tag_configure("pendiente", background="#FFEBEE")
        self.cuentas_tree.tag_configure("parcial", background="#FFF3E0")
        self.cuentas_tree.tag_configure("pagado", background="#E8F5E9")
        
        # Actualizar tarjetas
        self.total_pendiente_card.valor_label.configure(text=f"${total_pendiente:,.0f}")
        self.num_cuentas_card.valor_label.configure(text=str(num_cuentas_activas))
        self.total_recuperado_card.valor_label.configure(text=f"${total_recuperado:,.0f}")
    
    def registrar_pago(self):
        """Abre diálogo para registrar un pago a una cuenta"""
        selection = self.cuentas_tree.focus()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una cuenta para registrar un pago.")
            return
        
        cuenta_data = self.cuentas_tree.item(selection)['values']
        cuenta_id = cuenta_data[0]
        saldo_str = cuenta_data[3].replace('$', '').replace(',', '')
        saldo = float(saldo_str)
        
        if saldo <= 0:
            messagebox.showinfo("Información", "Esta cuenta ya está completamente pagada.")
            return
        
        RegistrarPagoDialog(self, cuenta_id, cuenta_data[1], saldo, self.cargar_cuentas)
    
    def ver_historial_pagos(self):
        """Muestra el historial de pagos de una cuenta"""
        selection = self.cuentas_tree.focus()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione una cuenta para ver su historial.")
            return
        
        cuenta_data = self.cuentas_tree.item(selection)['values']
        cuenta_id = cuenta_data[0]
        
        HistorialPagosDialog(self, cuenta_id, cuenta_data[1])
    
    # ==================== TAB DE GASTOS ====================
    
    def _crear_tab_gastos(self, tab):
        """Crea la interfaz para gestionar gastos (compacta)"""
        # Título y botones (más compacto)
        header_frame = ctk.CTkFrame(tab, fg_color="transparent")
        header_frame.pack(fill="x", padx=8, pady=8)
        
        ctk.CTkLabel(
            header_frame,
            text="💸 Gestión de Gastos",
            font=("Arial", 16, "bold")
        ).pack(side="left")
        
        ctk.CTkButton(
            header_frame,
            text="➕ Registrar Gasto",
            command=self.agregar_gasto,
            height=32,
            width=150,
            fg_color="green",
            hover_color="darkgreen",
            font=("Arial", 11, "bold")
        ).pack(side="right", padx=4)
        
        # Filtro por fechas (más compacto)
        date_frame = ctk.CTkFrame(tab, fg_color="transparent")
        date_frame.pack(fill="x", padx=8, pady=(0, 8))
        
        ctk.CTkLabel(date_frame, text="Desde:", font=("Arial", 10)).pack(side="left", padx=(0, 4))
        
        self.gastos_start_date = DateEntry(date_frame, date_pattern='y-mm-dd', width=12)
        self.gastos_start_date.set_date(datetime.now() - timedelta(days=30))
        self.gastos_start_date.pack(side="left", padx=(0, 8))
        
        ctk.CTkLabel(date_frame, text="Hasta:", font=("Arial", 10)).pack(side="left", padx=(0, 4))
        
        self.gastos_end_date = DateEntry(date_frame, date_pattern='y-mm-dd', width=12)
        self.gastos_end_date.pack(side="left", padx=(0, 8))
        
        ctk.CTkButton(
            date_frame,
            text="🔍 Filtrar",
            command=self.cargar_gastos,
            width=80,
            height=28,
            font=("Arial", 10)
        ).pack(side="left", padx=4)
        
        # Tarjeta de resumen
        summary_frame = ctk.CTkFrame(tab)
        summary_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.total_gastos_card = self._crear_tarjeta_resumen(
            summary_frame,
            "💸 TOTAL GASTOS DEL PERÍODO",
            "$0",
            "red"
        )
        self.total_gastos_card.pack(padx=10, pady=10)
        
        # Tabla de gastos (con altura controlada)
        table_frame = ctk.CTkFrame(tab)
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        
        cols = ('id', 'fecha', 'monto', 'categoria', 'comentario', 'usuario')
        self.gastos_tree = ttk.Treeview(table_frame, columns=cols, show='headings', height=12)
        self.gastos_tree.heading('id', text='ID')
        self.gastos_tree.column('id', width=50, anchor="center")
        self.gastos_tree.heading('fecha', text='Fecha')
        self.gastos_tree.column('fecha', width=150, anchor="center")
        self.gastos_tree.heading('monto', text='Monto')
        self.gastos_tree.column('monto', width=120, anchor="e")
        self.gastos_tree.heading('categoria', text='Categoría')
        self.gastos_tree.column('categoria', width=150)
        self.gastos_tree.heading('comentario', text='Descripción')
        self.gastos_tree.column('comentario', width=300)
        self.gastos_tree.heading('usuario', text='Usuario')
        self.gastos_tree.column('usuario', width=120)
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.gastos_tree.yview)
        self.gastos_tree.configure(yscrollcommand=scrollbar.set)
        
        self.gastos_tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))
        
        # Botones de acción (SIEMPRE VISIBLES en un frame fijo)
        button_frame = ctk.CTkFrame(tab, fg_color="gray20")
        button_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkButton(
            button_frame,
            text="🗑️ Eliminar Gasto Seleccionado",
            command=self.eliminar_gasto,
            height=45,
            fg_color="red",
            hover_color="darkred",
            font=("Arial", 13, "bold")
        ).pack(padx=10, pady=8, fill="x")
        
        # Cargar datos iniciales
        self.cargar_gastos()
    
    def cargar_gastos(self):
        """Carga los gastos desde la base de datos"""
        # Limpiar tabla
        for i in self.gastos_tree.get_children():
            self.gastos_tree.delete(i)
        
        # Obtener rango de fechas
        fecha_inicio = self.gastos_start_date.get_date().strftime('%Y-%m-%d 00:00:00')
        fecha_fin = self.gastos_end_date.get_date().strftime('%Y-%m-%d 23:59:59')
        
        # Cargar gastos
        gastos = db.get_gastos(fecha_inicio, fecha_fin)
        
        total_gastos = 0
        
        for gasto in gastos:
            id, monto, categoria, comentario, fecha, usuario = gasto
            total_gastos += monto
            
            self.gastos_tree.insert(
                '',
                'end',
                values=(
                    id,
                    fecha,
                    f"${monto:,.0f}",
                    categoria or "Sin categoría",
                    comentario,
                    usuario or "N/A"
                )
            )
        
        # Actualizar tarjeta
        self.total_gastos_card.valor_label.configure(text=f"${total_gastos:,.0f}")
    
    def agregar_gasto(self):
        """Abre diálogo para agregar un nuevo gasto"""
        AgregarGastoDialog(self, self.current_user, self.cargar_gastos)
    
    def eliminar_gasto(self):
        """Elimina un gasto seleccionado"""
        selection = self.gastos_tree.focus()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un gasto para eliminar.")
            return
        
        gasto_data = self.gastos_tree.item(selection)['values']
        gasto_id = gasto_data[0]
        monto = gasto_data[2]
        
        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar este gasto de {monto}?"):
            db.delete_gasto(gasto_id)
            messagebox.showinfo("Éxito", "Gasto eliminado correctamente.")
            self.cargar_gastos()


# ==================== DIÁLOGOS ====================

class RegistrarPagoDialog(ctk.CTkToplevel):
    """Diálogo para registrar un pago a una cuenta por cobrar"""
    def __init__(self, parent, cuenta_id, cliente_nombre, saldo, callback):
        super().__init__(parent)
        self.title("Registrar Pago")
        
        # Tamaño suficiente para mostrar todos los elementos
        window_width = 550
        window_height = 550  # Aumentado para que los botones se vean
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (window_width // 2)
        y = (self.winfo_screenheight() // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.transient(parent)
        self.grab_set()
        
        self.cuenta_id = cuenta_id
        self.saldo = saldo
        self.callback = callback
        
        self.create_widgets(cliente_nombre)
    
    def create_widgets(self, cliente_nombre):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        ctk.CTkLabel(
            main_frame,
            text="💵 Registrar Pago",
            font=("Arial", 20, "bold")
        ).pack(pady=(0, 20))
        
        # Info de cuenta
        info_frame = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=10)
        info_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            info_frame,
            text=f"Cliente: {cliente_nombre}",
            font=("Arial", 13, "bold")
        ).pack(pady=(10, 5), padx=10, anchor="w")
        
        ctk.CTkLabel(
            info_frame,
            text=f"Saldo Pendiente: ${self.saldo:,.0f}",
            font=("Arial", 13),
            text_color="orange"
        ).pack(pady=(0, 10), padx=10, anchor="w")
        
        # Monto del pago
        ctk.CTkLabel(
            main_frame,
            text="Monto del Pago:",
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.monto_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Ingrese el monto",
            height=40,
            font=("Arial", 14)
        )
        self.monto_entry.pack(fill="x", pady=(0, 15))
        self.monto_entry.insert(0, str(int(self.saldo)))
        
        # Método de pago
        ctk.CTkLabel(
            main_frame,
            text="Método de Pago:",
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.metodo_combo = ctk.CTkComboBox(
            main_frame,
            values=["Efectivo", "Tarjeta de Débito", "Transferencia"],
            height=40
        )
        self.metodo_combo.pack(fill="x", pady=(0, 15))
        
        # Comentario
        ctk.CTkLabel(
            main_frame,
            text="Comentario (opcional):",
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.comentario_text = ctk.CTkTextbox(main_frame, height=60)
        self.comentario_text.pack(fill="x", pady=(0, 15))
        
        # Botones (SIEMPRE VISIBLES)
        button_frame = ctk.CTkFrame(main_frame, fg_color="gray20")
        button_frame.pack(fill="x", pady=(10, 0))
        button_frame.grid_columnconfigure((0, 1), weight=1)
        
        ctk.CTkButton(
            button_frame,
            text="❌ Cancelar",
            command=self.destroy,
            height=45,
            fg_color="gray",
            hover_color="darkgray",
            font=("Arial", 13, "bold")
        ).grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        ctk.CTkButton(
            button_frame,
            text="💾 Guardar Pago",
            command=self.guardar_pago,
            height=45,
            fg_color="green",
            hover_color="darkgreen",
            font=("Arial", 13, "bold")
        ).grid(row=0, column=1, padx=5, pady=5, sticky="ew")
    
    def guardar_pago(self):
        """Guarda el pago en la base de datos"""
        try:
            monto = float(self.monto_entry.get().strip())
            
            if monto <= 0:
                messagebox.showerror("Error", "El monto debe ser mayor a cero.", parent=self)
                return
            
            if monto > self.saldo:
                if not messagebox.askyesno("Confirmar", f"El monto ingresado (${monto:,.0f}) es mayor al saldo pendiente (${self.saldo:,.0f}). ¿Desea continuar?", parent=self):
                    return
            
            metodo = self.metodo_combo.get()
            comentario = self.comentario_text.get("1.0", "end-1c").strip()
            
            # Registrar pago
            success = db.add_pago_credito(self.cuenta_id, monto, metodo, comentario)
            
            if success:
                messagebox.showinfo("Éxito", "Pago registrado correctamente.", parent=self)
                self.callback()
                self.destroy()
            else:
                messagebox.showerror("Error", "No se pudo registrar el pago.", parent=self)
        
        except ValueError:
            messagebox.showerror("Error", "Por favor ingrese un monto válido.", parent=self)


class HistorialPagosDialog(ctk.CTkToplevel):
    """Diálogo para ver el historial de pagos de una cuenta"""
    def __init__(self, parent, cuenta_id, cliente_nombre):
        super().__init__(parent)
        self.title(f"Historial de Pagos - {cliente_nombre}")
        self.geometry("800x500")
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.winfo_screenheight() // 2) - (500 // 2)
        self.geometry(f"800x500+{x}+{y}")
        
        self.transient(parent)
        self.grab_set()
        
        self.cuenta_id = cuenta_id
        
        self.create_widgets(cliente_nombre)
        self.cargar_pagos()
    
    def create_widgets(self, cliente_nombre):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        ctk.CTkLabel(
            main_frame,
            text=f"📋 Historial de Pagos - {cliente_nombre}",
            font=("Arial", 18, "bold")
        ).pack(pady=(0, 20))
        
        # Tabla de pagos
        cols = ('fecha', 'monto', 'metodo', 'comentario')
        self.pagos_tree = ttk.Treeview(main_frame, columns=cols, show='headings')
        self.pagos_tree.heading('fecha', text='Fecha')
        self.pagos_tree.column('fecha', width=150, anchor="center")
        self.pagos_tree.heading('monto', text='Monto Abonado')
        self.pagos_tree.column('monto', width=120, anchor="e")
        self.pagos_tree.heading('metodo', text='Método')
        self.pagos_tree.column('metodo', width=150)
        self.pagos_tree.heading('comentario', text='Comentario')
        self.pagos_tree.column('comentario', width=250)
        
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.pagos_tree.yview)
        self.pagos_tree.configure(yscrollcommand=scrollbar.set)
        
        self.pagos_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Botón cerrar
        ctk.CTkButton(
            self,
            text="Cerrar",
            command=self.destroy,
            height=40,
            width=150
        ).pack(pady=(0, 20))
    
    def cargar_pagos(self):
        """Carga los pagos de la cuenta"""
        pagos = db.get_pagos_by_cuenta(self.cuenta_id)
        
        for pago in pagos:
            id, monto, fecha, metodo, comentario = pago
            self.pagos_tree.insert(
                '',
                'end',
                values=(
                    fecha,
                    f"${monto:,.0f}",
                    metodo,
                    comentario or "Sin comentario"
                )
            )


class AgregarGastoDialog(ctk.CTkToplevel):
    """Diálogo para agregar un nuevo gasto"""
    def __init__(self, parent, current_user, callback):
        super().__init__(parent)
        self.title("Registrar Gasto")
        self.geometry("550x550")
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (550 // 2)
        y = (self.winfo_screenheight() // 2) - (550 // 2)
        self.geometry(f"550x550+{x}+{y}")
        
        self.transient(parent)
        self.grab_set()
        
        self.current_user = current_user
        self.callback = callback
        
        self.create_widgets()
    
    def create_widgets(self):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        ctk.CTkLabel(
            main_frame,
            text="💸 Registrar Nuevo Gasto",
            font=("Arial", 20, "bold")
        ).pack(pady=(0, 20))
        
        # Monto
        ctk.CTkLabel(
            main_frame,
            text="Monto del Gasto:",
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.monto_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Ingrese el monto",
            height=40,
            font=("Arial", 14)
        )
        self.monto_entry.pack(fill="x", pady=(0, 15))
        
        # Categoría
        ctk.CTkLabel(
            main_frame,
            text="Categoría:",
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.categoria_combo = ctk.CTkComboBox(
            main_frame,
            values=[
                "Alimentos y Bebidas",
                "Suministros",
                "Servicios",
                "Mantenimiento",
                "Salarios",
                "Transporte",
                "Otros"
            ],
            height=40
        )
        self.categoria_combo.pack(fill="x", pady=(0, 15))
        
        # Descripción
        ctk.CTkLabel(
            main_frame,
            text="Descripción:",
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.comentario_text = ctk.CTkTextbox(main_frame, height=100)
        self.comentario_text.pack(fill="x", pady=(0, 15))
        
        # Checkbox para enviar a Telegram
        self.enviar_telegram_var = ctk.BooleanVar(value=True)
        self.enviar_telegram_check = ctk.CTkCheckBox(
            main_frame,
            text="📱 Enviar notificación a Telegram",
            variable=self.enviar_telegram_var,
            font=("Arial", 12)
        )
        self.enviar_telegram_check.pack(pady=(0, 20))
        
        # Botones
        button_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        button_frame.pack(fill="x")
        
        ctk.CTkButton(
            button_frame,
            text="💾 Guardar Gasto",
            command=self.guardar_gasto,
            height=40,
            fg_color="green",
            hover_color="darkgreen",
            font=("Arial", 13, "bold")
        ).pack(side="right", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            button_frame,
            text="Cancelar",
            command=self.destroy,
            height=40,
            fg_color="gray",
            hover_color="darkgray"
        ).pack(side="left", padx=5, expand=True, fill="x")
    
    def guardar_gasto(self):
        """Guarda el gasto en la base de datos"""
        try:
            monto = float(self.monto_entry.get().strip())
            
            if monto <= 0:
                messagebox.showerror("Error", "El monto debe ser mayor a cero.", parent=self)
                return
            
            categoria = self.categoria_combo.get()
            comentario = self.comentario_text.get("1.0", "end-1c").strip()
            
            if not comentario:
                messagebox.showerror("Error", "La descripción es obligatoria.", parent=self)
                return
            
            # Guardar gasto
            user_id = self.current_user.get('id') if self.current_user else None
            gasto_id = db.add_gasto(monto, comentario, user_id, categoria)
            
            # Enviar a Telegram si está activado
            if self.enviar_telegram_var.get():
                bot = telegram_utils.get_telegram_bot()
                if bot.is_configured():
                    gasto_data = {
                        'monto': monto,
                        'categoria': categoria,
                        'comentario': comentario,
                        'usuario': self.current_user.get('username') if self.current_user else 'N/A'
                    }
                    success, message = bot.send_gasto_report(gasto_data)
                    if not success:
                        messagebox.showwarning(
                            "Advertencia",
                            f"Gasto guardado pero no se pudo enviar a Telegram:\n{message}",
                            parent=self
                        )
            
            messagebox.showinfo("Éxito", "Gasto registrado correctamente.", parent=self)
            self.callback()
            self.destroy()
        
        except ValueError:
            messagebox.showerror("Error", "Por favor ingrese un monto válido.", parent=self)

