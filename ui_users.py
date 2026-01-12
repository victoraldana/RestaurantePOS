# ui_users.py
import customtkinter as ctk
from tkinter import ttk, messagebox
import database as db

class UsersManagerDialog(ctk.CTkToplevel):
    def __init__(self, parent, current_user):
        super().__init__(parent)
        self.current_user = current_user
        
        self.title("Gestión de Usuarios")
        self.geometry("700x500")
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (700 // 2)
        y = (self.winfo_screenheight() // 2) - (500 // 2)
        self.geometry(f"700x500+{x}+{y}")
        
        self.create_widgets()
        self.load_users()
        
    def create_widgets(self):
        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="👤 Gestión de Usuarios",
            font=("Arial", 20, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Información
        info_label = ctk.CTkLabel(
            main_frame,
            text=f"Usuario actual: {self.current_user['username']} ({self.current_user['role'].capitalize()})",
            font=("Arial", 12),
            text_color="cyan"
        )
        info_label.pack(pady=(0, 10))
        
        # Lista de usuarios
        list_frame = ctk.CTkFrame(main_frame)
        list_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        columns = ('id', 'usuario', 'rol', 'creado', 'ultimo_login')
        self.users_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        self.users_tree.heading('id', text='ID')
        self.users_tree.column('id', width=50)
        self.users_tree.heading('usuario', text='Usuario')
        self.users_tree.column('usuario', width=150)
        self.users_tree.heading('rol', text='Rol')
        self.users_tree.column('rol', width=120)
        self.users_tree.heading('creado', text='Creado')
        self.users_tree.column('creado', width=150)
        self.users_tree.heading('ultimo_login', text='Último Login')
        self.users_tree.column('ultimo_login', width=150)
        
        self.users_tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))
        
        # Doble clic para cambiar contraseña
        self.users_tree.bind("<Double-1>", lambda e: self.change_password())
        
        # Botones de acción
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkButton(
            buttons_frame,
            text="🔑 Cambiar Contraseña",
            command=self.change_password,
            font=("Arial", 12, "bold"),
            height=40,
            fg_color="orange",
            hover_color="darkorange"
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
    
    def load_users(self):
        """Carga todos los usuarios"""
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
        
        users = db.get_all_users()
        
        for user in users:
            self.users_tree.insert('', 'end', values=(
                user[0],  # id
                user[1],  # username
                user[2].capitalize(),  # role
                user[3][:19] if user[3] else '',  # created_at
                user[4][:19] if user[4] else 'Nunca'  # last_login
            ))
    
    def change_password(self):
        """Cambia la contraseña de un usuario"""
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Seleccione un usuario para cambiar la contraseña.")
            return
        
        item = self.users_tree.item(selection[0])
        username = item['values'][1]
        
        ChangePasswordDialog(self, username, self.load_users)


class ChangePasswordDialog(ctk.CTkToplevel):
    def __init__(self, parent, username, callback=None):
        super().__init__(parent)
        self.username = username
        self.callback = callback
        
        self.title(f"Cambiar Contraseña - {username}")
        self.geometry("450x400")
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (450 // 2)
        y = (self.winfo_screenheight() // 2) - (400 // 2)
        self.geometry(f"450x400+{x}+{y}")
        
        self.create_widgets()
    
    def create_widgets(self):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Título
        ctk.CTkLabel(
            main_frame,
            text=f"🔑 Cambiar Contraseña",
            font=("Arial", 20, "bold")
        ).pack(pady=(0, 10))
        
        ctk.CTkLabel(
            main_frame,
            text=f"Usuario: {self.username}",
            font=("Arial", 14),
            text_color="cyan"
        ).pack(pady=(0, 30))
        
        # Nueva contraseña
        ctk.CTkLabel(
            main_frame,
            text="Nueva Contraseña:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.password_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Ingrese nueva contraseña",
            height=40,
            show="•"
        )
        self.password_entry.pack(fill="x", pady=(0, 20))
        
        # Confirmar contraseña
        ctk.CTkLabel(
            main_frame,
            text="Confirmar Contraseña:",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.confirm_password_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="Confirme la contraseña",
            height=40,
            show="•"
        )
        self.confirm_password_entry.pack(fill="x", pady=(0, 30))
        self.confirm_password_entry.bind("<Return>", lambda e: self.save_password())
        
        # Mostrar/ocultar contraseñas
        self.show_password_var = ctk.BooleanVar(value=False)
        show_password_check = ctk.CTkCheckBox(
            main_frame,
            text="Mostrar contraseñas",
            variable=self.show_password_var,
            command=self.toggle_password_visibility
        )
        show_password_check.pack(pady=(0, 20))
        
        # Botones
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.pack(fill="x")
        
        ctk.CTkButton(
            buttons_frame,
            text="Guardar",
            command=self.save_password,
            font=("Arial", 14, "bold"),
            height=45,
            fg_color="green",
            hover_color="darkgreen"
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            buttons_frame,
            text="Cancelar",
            command=self.destroy,
            font=("Arial", 14),
            height=45,
            fg_color="gray",
            hover_color="darkgray"
        ).pack(side="right", padx=5)
        
        self.password_entry.focus()
    
    def toggle_password_visibility(self):
        """Muestra u oculta las contraseñas"""
        if self.show_password_var.get():
            self.password_entry.configure(show="")
            self.confirm_password_entry.configure(show="")
        else:
            self.password_entry.configure(show="•")
            self.confirm_password_entry.configure(show="•")
    
    def save_password(self):
        """Guarda la nueva contraseña"""
        password = self.password_entry.get()
        confirm = self.confirm_password_entry.get()
        
        if not password:
            messagebox.showerror("Error", "La contraseña no puede estar vacía.", parent=self)
            return
        
        if len(password) < 4:
            messagebox.showerror("Error", "La contraseña debe tener al menos 4 caracteres.", parent=self)
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Las contraseñas no coinciden.", parent=self)
            return
        
        if messagebox.askyesno("Confirmar", f"¿Cambiar la contraseña del usuario '{self.username}'?", parent=self):
            try:
                db.change_user_password(self.username, password)
                messagebox.showinfo("Éxito", "Contraseña cambiada correctamente.", parent=self)
                
                if self.callback:
                    self.callback()
                
                self.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al cambiar contraseña:\n{str(e)}", parent=self)




