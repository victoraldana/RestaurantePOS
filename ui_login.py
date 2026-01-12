# ui_login.py
import customtkinter as ctk
from tkinter import messagebox
import database as db

class LoginDialog(ctk.CTkToplevel):
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.callback = callback
        self.user_data = None
        
        self.title("Iniciar Sesión - HandRolls POS")
        self.geometry("450x500")
        self.resizable(False, False)
        
        # Hacer modal
        self.transient(parent)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (450 // 2)
        y = (self.winfo_screenheight() // 2) - (500 // 2)
        self.geometry(f"450x500+{x}+{y}")
        
        # No permitir cerrar con X
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.create_widgets()
        
    def create_widgets(self):
        # Frame principal
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Logo/Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="🍣 HandRolls POS",
            font=("Arial", 32, "bold")
        )
        title_label.pack(pady=(20, 10))
        
        subtitle_label = ctk.CTkLabel(
            main_frame,
            text="Sistema de Punto de Venta",
            font=("Arial", 14),
            text_color="gray"
        )
        subtitle_label.pack(pady=(0, 30))
        
        # Frame de login
        login_frame = ctk.CTkFrame(main_frame)
        login_frame.pack(fill="both", expand=True, pady=20)
        
        # Usuario
        ctk.CTkLabel(
            login_frame,
            text="Usuario:",
            font=("Arial", 14, "bold")
        ).pack(pady=(30, 5), padx=20, anchor="w")
        
        self.username_entry = ctk.CTkEntry(
            login_frame,
            placeholder_text="Ingrese su usuario",
            font=("Arial", 12),
            height=40
        )
        self.username_entry.pack(pady=(0, 20), padx=20, fill="x")
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus())
        
        # Contraseña
        ctk.CTkLabel(
            login_frame,
            text="Contraseña:",
            font=("Arial", 14, "bold")
        ).pack(pady=(0, 5), padx=20, anchor="w")
        
        self.password_entry = ctk.CTkEntry(
            login_frame,
            placeholder_text="Ingrese su contraseña",
            font=("Arial", 12),
            height=40,
            show="•"
        )
        self.password_entry.pack(pady=(0, 30), padx=20, fill="x")
        self.password_entry.bind("<Return>", lambda e: self.login())
        
        # Botón de login
        self.login_button = ctk.CTkButton(
            login_frame,
            text="Iniciar Sesión",
            command=self.login,
            font=("Arial", 14, "bold"),
            height=45,
            fg_color="green",
            hover_color="darkgreen"
        )
        self.login_button.pack(pady=(0, 20), padx=20, fill="x")
        
        # Botón de salir
        exit_button = ctk.CTkButton(
            login_frame,
            text="Salir",
            command=self.exit_app,
            font=("Arial", 12),
            height=35,
            fg_color="gray",
            hover_color="darkgray"
        )
        exit_button.pack(pady=(0, 20), padx=20, fill="x")
        
        # Información
        info_label = ctk.CTkLabel(
            main_frame,
            text="Usuarios por defecto:\nadmin / admin123\ncajero / cajero123",
            font=("Arial", 10),
            text_color="gray"
        )
        info_label.pack(pady=(10, 0))
        
        # Focus inicial
        self.username_entry.focus()
        
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Por favor ingrese usuario y contraseña.", parent=self)
            return
        
        # Autenticar
        user = db.authenticate_user(username, password)
        
        if user:
            self.user_data = user
            messagebox.showinfo("Éxito", f"Bienvenido {user['username']}!\nRol: {user['role'].capitalize()}", parent=self)
            self.destroy()
            if self.callback:
                self.callback(user)
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos.", parent=self)
            self.password_entry.delete(0, 'end')
            self.username_entry.focus()
    
    def on_close(self):
        """Evitar cerrar sin autenticación"""
        if messagebox.askyesno("Salir", "¿Desea salir de la aplicación?", parent=self):
            self.exit_app()
    
    def exit_app(self):
        """Salir de la aplicación"""
        self.destroy()
        # Cerrar ventana padre (la app principal)
        if self.master:
            self.master.quit()




