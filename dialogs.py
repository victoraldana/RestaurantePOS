# dialogs.py
import customtkinter as ctk
from tkinter import ttk, messagebox

class PaymentDialog(ctk.CTkToplevel):
    def __init__(self, master, total, callback, client_info=None):
        super().__init__(master)
        self.transient(master)
        self.grab_set()
        self.title("Procesar Pago")
        
        # Tamaño fijo en 1000px de ancho y fullscreen en altura
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = 1000  # Ancho fijo de 1000px
        window_height = min(int(screen_height * 0.90), screen_height - 100)  # Casi fullscreen en altura
        
        # Centrar ventana
        self.update_idletasks()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.total_a_pagar = total
        self.callback = callback
        self.pagos = []
        self.metodo_seleccionado = None
        self.client_info = client_info  # {'id': client_id, 'name': client_name}

        # Configurar grid
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(1, weight=1)  # Fila del contenido principal
        self.grid_rowconfigure(0, weight=0)  # Fila de totales (tamaño fijo)
        self.grid_rowconfigure(2, weight=0)  # Fila de botones (tamaño fijo)
        
        totals_frame = ctk.CTkFrame(self)
        totals_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=10)
        totals_frame.grid_columnconfigure((0,1,2), weight=1)

        self.total_label = ctk.CTkLabel(totals_frame, text=f"Total a Pagar: ${total:,.0f}", font=("Arial", 16, "bold"))
        self.total_label.grid(row=0, column=0, pady=10)
        self.pagado_label = ctk.CTkLabel(totals_frame, text="Pagado: $0", font=("Arial", 16, "bold"), text_color="cyan")
        self.pagado_label.grid(row=0, column=1, pady=10)
        self.restante_label = ctk.CTkLabel(totals_frame, text=f"Restante: ${total:,.0f}", font=("Arial", 16, "bold"), text_color="orange")
        self.restante_label.grid(row=0, column=2, pady=10)

        input_frame = ctk.CTkFrame(self)
        input_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        input_frame.grid_columnconfigure(0, weight=1)
        
        # Botones de métodos de pago
        ctk.CTkLabel(input_frame, text="Método de Pago", font=("Arial", 14, "bold")).pack(pady=(10,5), padx=10)
        
        metodos_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
        metodos_frame.pack(pady=5, padx=10, fill="x")
        metodos_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Primera fila de métodos
        self.btn_efectivo = ctk.CTkButton(
            metodos_frame,
            text="💵 Efectivo",
            command=lambda: self._seleccionar_metodo("Efectivo"),
            height=50,
            font=("Arial", 13, "bold"),
            fg_color="green",
            hover_color="darkgreen"
        )
        self.btn_efectivo.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        self.btn_debito = ctk.CTkButton(
            metodos_frame,
            text="💳 Tarjeta Débito",
            command=lambda: self._seleccionar_metodo("Tarjeta de Débito"),
            height=50,
            font=("Arial", 13, "bold"),
            fg_color="blue",
            hover_color="darkblue"
        )
        self.btn_debito.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        self.btn_transferencia = ctk.CTkButton(
            metodos_frame,
            text="🏦 Transferencia",
            command=lambda: self._seleccionar_metodo("Transferencia"),
            height=50,
            font=("Arial", 13, "bold"),
            fg_color="purple",
            hover_color="#6a1b9a"
        )
        self.btn_transferencia.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        
        # Segunda fila: Crédito (solo disponible con cliente)
        self.btn_credito = ctk.CTkButton(
            metodos_frame,
            text="🔖 Crédito" + ("" if client_info else " (Requiere Cliente)"),
            command=lambda: self._seleccionar_metodo_credito(),
            height=50,
            font=("Arial", 13, "bold"),
            fg_color="orange" if client_info else "gray",
            hover_color="darkorange" if client_info else "darkgray",
            state="normal" if client_info else "disabled"
        )
        self.btn_credito.grid(row=1, column=0, columnspan=3, padx=5, pady=5, sticky="ew")
        
        # Método seleccionado
        self.metodo_label = ctk.CTkLabel(
            input_frame, 
            text="Seleccione un método de pago", 
            font=("Arial", 12, "italic"),
            text_color="gray"
        )
        self.metodo_label.pack(pady=(5,10), padx=10)
        
        # Monto
        ctk.CTkLabel(input_frame, text="Monto a Pagar", font=("Arial", 14, "bold")).pack(pady=(10,2), padx=10)
        self.monto_entry = ctk.CTkEntry(
            input_frame, 
            placeholder_text="Ingrese el monto",
            height=40,
            font=("Arial", 14)
        )
        self.monto_entry.pack(pady=5, padx=10, fill="x")
        
        ctk.CTkButton(
            input_frame, 
            text="➕ Agregar Pago", 
            command=self._agregar_pago,
            height=40,
            font=("Arial", 13, "bold"),
            fg_color="orange",
            hover_color="darkorange"
        ).pack(pady=15, padx=10, fill="x")
        
        ctk.CTkLabel(input_frame, text="Comentario de la Orden (opcional)", font=("Arial", 12, "bold")).pack(pady=(10,2), padx=10)
        self.comentario_text = ctk.CTkTextbox(input_frame, height=60)
        self.comentario_text.pack(pady=5, padx=10, fill="x")

        payments_list_frame = ctk.CTkFrame(self)
        payments_list_frame.grid(row=1, column=1, sticky="nsew", padx=10, pady=5)
        cols = ('metodo', 'monto')
        self.pagos_tree = ttk.Treeview(payments_list_frame, columns=cols, show='headings', height=10)
        self.pagos_tree.heading('metodo', text='Método'); self.pagos_tree.column('metodo', width=150)
        self.pagos_tree.heading('monto', text='Monto'); self.pagos_tree.column('monto', width=100, anchor="e")
        self.pagos_tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Frame de botones de acción (SIEMPRE VISIBLE EN LA PARTE INFERIOR)
        action_frame = ctk.CTkFrame(self, fg_color="gray20")
        action_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=10)
        action_frame.grid_columnconfigure((0,1), weight=1)
        
        ctk.CTkButton(
            action_frame, 
            text="❌ Cancelar", 
            command=self.destroy, 
            fg_color="gray", 
            hover_color="darkgray",
            height=45,
            font=("Arial", 13, "bold")
        ).grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        self.finalizar_button = ctk.CTkButton(
            action_frame, 
            text="✅ Finalizar Venta", 
            command=self._finalizar, 
            state="disabled", 
            fg_color="green", 
            hover_color="darkgreen", 
            height=45,
            font=("Arial", 13, "bold")
        )
        self.finalizar_button.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        # Forzar actualización del layout
        self.update_idletasks()
        self._actualizar_totales()
    
    def _seleccionar_metodo(self, metodo):
        """Selecciona un método de pago y llena el monto si está vacío"""
        self.metodo_seleccionado = metodo
        
        # Actualizar la etiqueta con el método seleccionado
        self.metodo_label.configure(
            text=f"✅ Método: {metodo}",
            text_color="lightgreen",
            font=("Arial", 12, "bold")
        )
        
        # Si el campo de monto está vacío, llenarlo con el monto restante (sin comas)
        monto_actual = self.monto_entry.get().strip()
        if not monto_actual:
            total_pagado = sum(p['amount'] for p in self.pagos)
            restante = self.total_a_pagar - total_pagado
            # Convertir a int para eliminar decimales y luego a string sin comas
            self.monto_entry.delete(0, 'end')
            self.monto_entry.insert(0, str(int(restante)))
    
    def _seleccionar_metodo_credito(self):
        """Selecciona crédito como método de pago"""
        if not self.client_info:
            messagebox.showwarning(
                "Cliente Requerido",
                "Debe seleccionar un cliente para usar el método de pago a Crédito.",
                parent=self
            )
            return
        
        self._seleccionar_metodo("Crédito")

    def _agregar_pago(self):
        # Verificar que se haya seleccionado un método
        if not self.metodo_seleccionado:
            messagebox.showwarning("Advertencia", "Por favor, seleccione un método de pago.", parent=self)
            return
        
        monto_str = self.monto_entry.get().strip()
        try:
            monto = float(monto_str)
            if monto <= 0:
                messagebox.showerror("Error", "El monto debe ser positivo.", parent=self)
                return
        except ValueError:
            messagebox.showerror("Error", "Por favor, ingrese un monto válido.", parent=self)
            return
        
        self.pagos.append({'method': self.metodo_seleccionado, 'amount': monto})
        self.pagos_tree.insert('', 'end', values=(self.metodo_seleccionado, f"${monto:,.0f}"))
        self.monto_entry.delete(0, 'end')
        
        # Resetear método seleccionado
        self.metodo_seleccionado = None
        self.metodo_label.configure(
            text="Seleccione un método de pago",
            text_color="gray",
            font=("Arial", 12, "italic")
        )
        
        self._actualizar_totales()

    def _actualizar_totales(self):
        total_pagado = sum(p['amount'] for p in self.pagos)
        restante = self.total_a_pagar - total_pagado
        self.pagado_label.configure(text=f"Pagado: ${total_pagado:,.0f}")
        self.restante_label.configure(text=f"Restante: ${restante:,.0f}")
        if restante <= 0.01: # Use a small tolerance for float comparison
            self.finalizar_button.configure(state="normal")
            self.restante_label.configure(text_color="lightgreen")
        else:
            self.finalizar_button.configure(state="disabled")
            self.restante_label.configure(text_color="orange")
    
    def _finalizar(self):
        comentario = self.comentario_text.get("1.0", "end-1c").strip()
        self.callback(self.pagos, comentario)
        self.destroy()