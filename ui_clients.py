# ui_clients.py
import customtkinter as ctk
from tkinter import ttk, messagebox
import database as db

class ClientsManagerDialog(ctk.CTkToplevel):
    def __init__(self, parent, callback=None):
        super().__init__(parent)
        self.callback = callback
        
        self.title("Gestión de Clientes")
        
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
        self.load_clients()
        
    def create_widgets(self):
        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="👥 Gestión de Clientes",
            font=("Arial", 20, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Frame de búsqueda
        search_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(search_frame, text="Buscar:", font=("Arial", 12)).pack(side="left", padx=(0, 10))
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Nombre, teléfono o email...", width=300)
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self.filter_clients())
        
        ctk.CTkButton(
            search_frame,
            text="Limpiar",
            command=self.clear_search,
            width=80
        ).pack(side="left")
        
        # Lista de clientes
        list_frame = ctk.CTkFrame(main_frame)
        list_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        columns = ('id', 'nombre', 'telefono', 'email')
        self.clients_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.clients_tree.heading('id', text='ID')
        self.clients_tree.column('id', width=50)
        self.clients_tree.heading('nombre', text='Nombre')
        self.clients_tree.column('nombre', width=250)
        self.clients_tree.heading('telefono', text='Teléfono')
        self.clients_tree.column('telefono', width=150)
        self.clients_tree.heading('email', text='Email')
        self.clients_tree.column('email', width=200)
        
        self.clients_tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.clients_tree.yview)
        self.clients_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))
        
        # Doble clic para editar
        self.clients_tree.bind("<Double-1>", lambda e: self.edit_client())
        
        # Botones de acción
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkButton(
            buttons_frame,
            text="➕ Agregar Cliente",
            command=self.add_client,
            font=("Arial", 12, "bold"),
            height=40,
            fg_color="green",
            hover_color="darkgreen"
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            buttons_frame,
            text="✏️ Editar Cliente",
            command=self.edit_client,
            font=("Arial", 12, "bold"),
            height=40
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            buttons_frame,
            text="🗑️ Eliminar Cliente",
            command=self.delete_client,
            font=("Arial", 12, "bold"),
            height=40,
            fg_color="red",
            hover_color="darkred"
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            buttons_frame,
            text="Cerrar",
            command=self.destroy,
            font=("Arial", 12),
            height=40,
            fg_color="gray",
            hover_color="darkgray"
        ).pack(side="left", padx=5, expand=True, fill="x")
    
    def load_clients(self):
        """Carga todos los clientes"""
        for item in self.clients_tree.get_children():
            self.clients_tree.delete(item)
        
        clients = db.get_all_clients()
        self.all_clients = clients  # Guardar para filtrar
        
        for client in clients:
            self.clients_tree.insert('', 'end', values=(
                client[0],  # id
                client[1],  # name
                client[2] or '',  # phone
                client[3] or ''   # email
            ))
    
    def filter_clients(self):
        """Filtra clientes según búsqueda"""
        search_term = self.search_entry.get().lower()
        
        for item in self.clients_tree.get_children():
            self.clients_tree.delete(item)
        
        for client in self.all_clients:
            # Buscar en nombre, teléfono y email
            if (search_term in client[1].lower() or 
                search_term in (client[2] or '').lower() or 
                search_term in (client[3] or '').lower()):
                self.clients_tree.insert('', 'end', values=(
                    client[0],
                    client[1],
                    client[2] or '',
                    client[3] or ''
                ))
    
    def clear_search(self):
        """Limpia búsqueda"""
        self.search_entry.delete(0, 'end')
        self.load_clients()
    
    def add_client(self):
        """Abre diálogo para agregar cliente"""
        ClientDialog(self, None, self.load_clients)
    
    def edit_client(self):
        """Abre diálogo para editar cliente"""
        selection = self.clients_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un cliente para editar.")
            return
        
        item = self.clients_tree.item(selection[0])
        client_id = item['values'][0]
        
        ClientDialog(self, client_id, self.load_clients)
    
    def delete_client(self):
        """Elimina un cliente"""
        selection = self.clients_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un cliente para eliminar.")
            return
        
        item = self.clients_tree.item(selection[0])
        client_id = item['values'][0]
        client_name = item['values'][1]
        
        if messagebox.askyesno("Confirmar", f"¿Eliminar el cliente '{client_name}'?\n\nEsta acción no se puede deshacer."):
            try:
                db.delete_client(client_id)
                messagebox.showinfo("Éxito", "Cliente eliminado correctamente.")
                self.load_clients()
                if self.callback:
                    self.callback()
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar cliente:\n{str(e)}")


class ClientDialog(ctk.CTkToplevel):
    def __init__(self, parent, client_id=None, callback=None):
        super().__init__(parent)
        self.client_id = client_id
        self.callback = callback
        
        self.title("Editar Cliente" if client_id else "Agregar Cliente")
        self.geometry("500x500")
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.winfo_screenheight() // 2) - (500 // 2)
        self.geometry(f"500x500+{x}+{y}")
        
        self.create_widgets()
        
        if client_id:
            self.load_client_data()
    
    def create_widgets(self):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title = "✏️ Editar Cliente" if self.client_id else "➕ Agregar Cliente"
        ctk.CTkLabel(main_frame, text=title, font=("Arial", 18, "bold")).pack(pady=(0, 20))
        
        # Nombre (requerido)
        ctk.CTkLabel(main_frame, text="Nombre: *", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        self.name_entry = ctk.CTkEntry(main_frame, placeholder_text="Nombre del cliente", height=35)
        self.name_entry.pack(fill="x", pady=(0, 15))
        
        # Teléfono
        ctk.CTkLabel(main_frame, text="Teléfono:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        self.phone_entry = ctk.CTkEntry(main_frame, placeholder_text="Teléfono (opcional)", height=35)
        self.phone_entry.pack(fill="x", pady=(0, 15))
        
        # Email
        ctk.CTkLabel(main_frame, text="Email:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        self.email_entry = ctk.CTkEntry(main_frame, placeholder_text="Email (opcional)", height=35)
        self.email_entry.pack(fill="x", pady=(0, 15))
        
        # Dirección
        ctk.CTkLabel(main_frame, text="Dirección:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(0, 5))
        self.address_text = ctk.CTkTextbox(main_frame, height=80)
        self.address_text.pack(fill="x", pady=(0, 20))
        
        # Botones
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.pack(fill="x")
        
        ctk.CTkButton(
            buttons_frame,
            text="Guardar",
            command=self.save_client,
            font=("Arial", 14, "bold"),
            height=40,
            fg_color="green",
            hover_color="darkgreen"
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            buttons_frame,
            text="Cancelar",
            command=self.destroy,
            font=("Arial", 14),
            height=40,
            fg_color="gray",
            hover_color="darkgray"
        ).pack(side="right", padx=5)
    
    def load_client_data(self):
        """Carga los datos del cliente para edición"""
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name, phone, email, address FROM clients WHERE id = ?", (self.client_id,))
        client = cursor.fetchone()
        conn.close()
        
        if client:
            self.name_entry.insert(0, client[0])
            if client[1]:
                self.phone_entry.insert(0, client[1])
            if client[2]:
                self.email_entry.insert(0, client[2])
            if client[3]:
                self.address_text.insert("1.0", client[3])
    
    def save_client(self):
        """Guarda el cliente"""
        name = self.name_entry.get().strip()
        
        if not name:
            messagebox.showerror("Error", "El nombre es requerido.", parent=self)
            return
        
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        address = self.address_text.get("1.0", "end-1c").strip()
        notes = ""  # Sin campo de notas en el formulario
        
        try:
            if self.client_id:
                # Editar
                db.update_client(self.client_id, name, phone, email, address, notes)
                messagebox.showinfo("Éxito", "Cliente actualizado correctamente.", parent=self)
            else:
                # Agregar
                db.add_client(name, phone, email, address, notes)
                messagebox.showinfo("Éxito", "Cliente agregado correctamente.", parent=self)
            
            if self.callback:
                self.callback()
            
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar cliente:\n{str(e)}", parent=self)


class ClientSelectorDialog(ctk.CTkToplevel):
    """Diálogo para seleccionar un cliente para una venta"""
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        
        self.title("Seleccionar Cliente")
        self.geometry("900x700")
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (900 // 2)
        y = (self.winfo_screenheight() // 2) - (700 // 2)
        self.geometry(f"900x700+{x}+{y}")
        
        # Permitir cerrar con ESC
        self.bind('<Escape>', lambda e: self.destroy())
        
        self.create_widgets()
        self.load_clients()
        
    def create_widgets(self):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="👤 Seleccionar Cliente para la Venta",
            font=("Arial", 20, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Búsqueda
        search_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(search_frame, text="🔍 Buscar:", font=("Arial", 14, "bold")).pack(side="left", padx=(0, 10))
        
        self.search_entry = ctk.CTkEntry(
            search_frame, 
            placeholder_text="Nombre, teléfono o email...", 
            height=40,
            font=("Arial", 13)
        )
        self.search_entry.pack(side="left", padx=(0, 10), fill="x", expand=True)
        self.search_entry.bind("<KeyRelease>", lambda e: self.filter_clients())
        
        ctk.CTkButton(
            search_frame,
            text="✕ Limpiar",
            command=self.clear_search,
            width=100,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color="red",
            hover_color="darkred"
        ).pack(side="left")
        
        # Lista de clientes
        list_frame = ctk.CTkFrame(main_frame)
        list_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        # Configurar estilo
        style = ttk.Style()
        style.configure("ClientTreeview.Treeview", rowheight=40, font=('Arial', 12))
        style.configure("ClientTreeview.Treeview.Heading", font=('Arial', 13, 'bold'))
        
        columns = ('id', 'nombre', 'telefono')
        self.clients_tree = ttk.Treeview(list_frame, columns=columns, show='headings', style="ClientTreeview.Treeview")
        
        self.clients_tree.heading('id', text='ID')
        self.clients_tree.column('id', width=60)
        self.clients_tree.heading('nombre', text='Nombre')
        self.clients_tree.column('nombre', width=350)
        self.clients_tree.heading('telefono', text='Teléfono')
        self.clients_tree.column('telefono', width=180)
        
        self.clients_tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.clients_tree.yview)
        self.clients_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))
        
        # Doble clic para seleccionar
        self.clients_tree.bind("<Double-1>", lambda e: self.select_client())
        
        # Botones
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(15, 0))
        
        ctk.CTkButton(
            buttons_frame,
            text="➕ Nuevo Cliente",
            command=self.create_new_client,
            font=("Arial", 13, "bold"),
            height=50,
            fg_color="green",
            hover_color="darkgreen"
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            buttons_frame,
            text="✅ Seleccionar",
            command=self.select_client,
            font=("Arial", 13, "bold"),
            height=50,
            fg_color="blue",
            hover_color="darkblue"
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            buttons_frame,
            text="❌ Sin Cliente",
            command=self.select_no_client,
            font=("Arial", 13, "bold"),
            height=50,
            fg_color="orange",
            hover_color="darkorange"
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            buttons_frame,
            text="Cancelar",
            command=self.destroy,
            font=("Arial", 13, "bold"),
            height=50,
            fg_color="gray",
            hover_color="darkgray"
        ).pack(side="left", padx=5, expand=True, fill="x")
    
    def load_clients(self):
        """Carga todos los clientes"""
        for item in self.clients_tree.get_children():
            self.clients_tree.delete(item)
        
        clients = db.get_all_clients()
        self.all_clients = clients
        
        for client in clients:
            self.clients_tree.insert('', 'end', values=(
                client[0],
                client[1],
                client[2] or ''
            ))
    
    def filter_clients(self):
        """Filtra clientes según búsqueda"""
        search_term = self.search_entry.get().lower()
        
        for item in self.clients_tree.get_children():
            self.clients_tree.delete(item)
        
        for client in self.all_clients:
            if (search_term in client[1].lower() or 
                search_term in (client[2] or '').lower()):
                self.clients_tree.insert('', 'end', values=(
                    client[0],
                    client[1],
                    client[2] or ''
                ))
    
    def clear_search(self):
        """Limpia búsqueda"""
        self.search_entry.delete(0, 'end')
        self.load_clients()
    
    def select_client(self):
        """Selecciona el cliente y cierra el diálogo"""
        selection = self.clients_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un cliente.")
            return
        
        item = self.clients_tree.item(selection[0])
        client_id = item['values'][0]
        client_name = item['values'][1]
        
        if self.callback:
            self.callback(client_id, client_name)
        
        self.destroy()
    
    def select_no_client(self):
        """Selecciona "Sin cliente" (consumidor final)"""
        if self.callback:
            self.callback(None, "Consumidor Final")
        
        self.destroy()
    
    def create_new_client(self):
        """Crea un nuevo cliente y lo selecciona automáticamente"""
        def on_client_created():
            # Recargar clientes
            self.load_clients()
            
            # Obtener el último cliente creado (el más reciente)
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM clients ORDER BY id DESC LIMIT 1")
            result = cursor.fetchone()
            conn.close()
            
            if result:
                client_id, client_name = result
                # Seleccionar automáticamente el nuevo cliente
                if self.callback:
                    self.callback(client_id, client_name)
                
                # Cerrar el selector
                self.destroy()
        
        ClientDialog(self, None, on_client_created)

