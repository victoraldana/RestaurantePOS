# ui_arma_tu_roll.py
import tkinter
import customtkinter as ctk
from tkinter import messagebox

class ArmaTuRollWizard(ctk.CTkToplevel):
    def __init__(self, master, callback):
        super().__init__(master)
        self.title("Arma tu Roll")
        
        # Tamaño responsive
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = min(int(screen_width * 0.65), 750)
        window_height = min(int(screen_height * 0.70), 550)
        
        self.transient(master); self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.app_callback = callback; self.main_app = master
        self.paso_actual_idx, self.grupo_actual_idx, self.configuracion_actual, self.cantidad_seleccionada = 0, 0, "", 0
        self.mostrar_paso_cantidad()
    
    def mostrar_paso_cantidad(self):
        self._limpiar_asistente()
        ctk.CTkLabel(self, text="SELECCIONA LA CANTIDAD DE PIEZAS", font=("Arial", 20, "bold")).pack(pady=20)
        grid_frame = ctk.CTkFrame(self, fg_color="transparent"); grid_frame.pack(expand=True, fill="both", padx=20, pady=10)
        grid_frame.grid_columnconfigure((0,1,2), weight=1); grid_frame.grid_rowconfigure(list(range(len(self.main_app.tabla_precios_personalizados)//3 + 1)), weight=1)
        for i, (cant, price) in enumerate(self.main_app.tabla_precios_personalizados.items()):
            row, col = divmod(i, 3)
            btn = ctk.CTkButton(grid_frame, text=f"{cant} PIEZAS\n${price:,.0f}", font=("Arial", 14, "bold"), command=lambda c=cant: self.seleccionar_cantidad_personalizada(c), height=100)
            btn.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)

    def seleccionar_cantidad_personalizada(self, cantidad):
        self.cantidad_seleccionada = cantidad
        if cantidad > 10:
            self._limpiar_asistente()
            ctk.CTkLabel(self, text=f"Has seleccionado {cantidad} piezas", font=("Arial", 20, "bold")).pack(pady=20)
            ctk.CTkLabel(self, text="¿Cómo quieres configurar los ingredientes?", font=("Arial", 16)).pack(pady=10)
            frame_opciones = ctk.CTkFrame(self, fg_color="transparent"); frame_opciones.pack(pady=30)
            ctk.CTkButton(frame_opciones, text="MISMOS INGREDIENTES", command=lambda: self.iniciar_seleccion_ingredientes("mismos"), fg_color="#007BFF", font=("Arial", 14, "bold"), height=80, width=250).grid(row=0, column=0, padx=10)
            ctk.CTkButton(frame_opciones, text="DIFERENTES CADA 10", command=lambda: self.iniciar_seleccion_ingredientes("diferentes"), fg_color="#28a745", font=("Arial", 14, "bold"), height=80, width=250).grid(row=0, column=1, padx=10)
        else: self.iniciar_seleccion_ingredientes("mismos")

    def iniciar_seleccion_ingredientes(self, configuracion):
        self.configuracion_actual = configuracion; self.paso_actual_idx = 0
        if configuracion == "mismos": self.pedido_en_curso = {'seleccion': tkinter.StringVar(), 'ingredientes': {}}
        else:
            self.num_grupos = self.cantidad_seleccionada // 10; self.grupo_actual_idx = 0
            self.grupos_en_curso = [{'seleccion': tkinter.StringVar(), 'ingredientes': {}} for _ in range(self.num_grupos)]
        self.mostrar_paso_ingrediente()

    def mostrar_paso_ingrediente(self):
        self._limpiar_asistente()
        contexto_actual, titulo_principal = self._get_contexto_asistente()
        nombre_paso = self.main_app.pasos_seleccion[self.paso_actual_idx]
        ctk.CTkLabel(self, text=titulo_principal, font=("Arial", 20, "bold")).pack(pady=5)
        ctk.CTkLabel(self, text=f"Paso {self.paso_actual_idx + 1}/{len(self.main_app.pasos_seleccion)}: {nombre_paso}", font=("Arial", 16)).pack(pady=(0, 20))
        opciones, var_seleccion = self.main_app.opciones_personalizadas[nombre_paso], contexto_actual['seleccion']
        var_seleccion.set(contexto_actual.get('ingredientes', {}).get(nombre_paso, ""))
        grid_frame = ctk.CTkFrame(self, fg_color="transparent"); grid_frame.pack(expand=True, fill="both", padx=20, pady=10)
        self._crear_grid_opciones(grid_frame, opciones, var_seleccion)
        self._crear_botones_navegacion()
        self._actualizar_feedback_visual(var_seleccion.get())

    def siguiente_paso(self):
        contexto_actual, _ = self._get_contexto_asistente()
        nombre_paso = self.main_app.pasos_seleccion[self.paso_actual_idx]
        if not contexto_actual['seleccion'].get(): messagebox.showerror("Error", f"Debes seleccionar una opción para {nombre_paso}.", parent=self); return
        contexto_actual['ingredientes'][nombre_paso] = contexto_actual['seleccion'].get()
        if self.paso_actual_idx < len(self.main_app.pasos_seleccion) - 1: self.paso_actual_idx += 1
        elif self.configuracion_actual == "diferentes" and self.grupo_actual_idx < self.num_grupos - 1: self.paso_actual_idx = 0; self.grupo_actual_idx += 1
        else: self.finalizar(); return
        self.mostrar_paso_ingrediente()
    
    def paso_anterior(self):
        if self.paso_actual_idx > 0: self.paso_actual_idx -= 1
        elif self.configuracion_actual == "diferentes" and self.grupo_actual_idx > 0:
            self.grupo_actual_idx -= 1; self.paso_actual_idx = len(self.main_app.pasos_seleccion) - 1
        self.mostrar_paso_ingrediente()
    
    def finalizar(self):
        producto_final = None
        if self.configuracion_actual == "mismos":
            ingredientes_list = [v for v in self.pedido_en_curso['ingredientes'].values() if v != "Omitir"]
            nombre = f"Roll Pers. ({self.cantidad_seleccionada} pz): " + ", ".join(ingredientes_list)
            producto_final = {'type': 'custom', 'name': nombre, 'price': self.main_app.tabla_precios_personalizados[self.cantidad_seleccionada], 'ingredients': ingredientes_list, 'piezas_totales': self.cantidad_seleccionada, 'num_grupos': 1}
        else:
            descripciones, todos_ingredientes = [], []
            num_grupos = self.cantidad_seleccionada // 10
            for i, grupo in enumerate(self.grupos_en_curso):
                ingredientes_grupo = [v for v in grupo['ingredientes'].values() if v != "Omitir"]
                # NO repetir ingredientes, cada grupo tiene sus propios ingredientes
                todos_ingredientes.extend(ingredientes_grupo)
                descripciones.append(f"Grp {i+1}: " + ", ".join(ingredientes_grupo))
            nombre_completo = f"Roll Pers. ({self.cantidad_seleccionada} pz) [" + " | ".join(descripciones) + "]"
            producto_final = {'type': 'custom', 'name': nombre_completo, 'price': self.main_app.tabla_precios_personalizados[self.cantidad_seleccionada], 'ingredients': todos_ingredientes, 'piezas_totales': self.cantidad_seleccionada, 'num_grupos': num_grupos}
        if producto_final: self.app_callback(producto_final)
        self.destroy()

    def _limpiar_asistente(self):
        for widget in self.winfo_children(): widget.destroy()
    def _get_contexto_asistente(self):
        if self.configuracion_actual == "mismos": return self.pedido_en_curso, f"Pedido de {self.cantidad_seleccionada} piezas"
        else: return self.grupos_en_curso[self.grupo_actual_idx], f"Grupo {self.grupo_actual_idx + 1} de {self.num_grupos}"
    def _crear_grid_opciones(self, parent, opciones, var_seleccion):
        self.buttons_opciones = []
        parent.grid_columnconfigure((0,1,2,3), weight=1); parent.grid_rowconfigure(list(range((len(opciones)+3)//4)), weight=1)
        for i, opcion in enumerate(opciones):
            row, col = divmod(i, 4)
            btn = ctk.CTkButton(parent, text=opcion, font=("Arial", 14), command=lambda opt=opcion: self._seleccionar_opcion(opt, var_seleccion))
            btn.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)
            self.buttons_opciones.append(btn)
    def _seleccionar_opcion(self, opcion, var_seleccion):
        var_seleccion.set(opcion); self._actualizar_feedback_visual(opcion)
    def _actualizar_feedback_visual(self, seleccion_actual):
        for btn in self.buttons_opciones:
            btn.configure(fg_color="#007BFF" if btn.cget("text") == seleccion_actual else ["#3a7ebf", "#1f538d"])
    def _crear_botones_navegacion(self):
        frame_botones = ctk.CTkFrame(self, fg_color="transparent"); frame_botones.pack(fill=tkinter.X, padx=20, pady=20)
        ctk.CTkButton(frame_botones, text="Cancelar", command=self.destroy, fg_color="gray").pack(side="left")
        if self.paso_actual_idx > 0 or (self.configuracion_actual == "diferentes" and self.grupo_actual_idx > 0):
            ctk.CTkButton(frame_botones, text="<< Atrás", command=self.paso_anterior, font=("Arial", 14, "bold")).pack(side="left", padx=10)
        es_ultimo = (self.paso_actual_idx == len(self.main_app.pasos_seleccion) - 1) and (self.configuracion_actual == "mismos" or self.grupo_actual_idx == self.num_grupos - 1)
        texto, color = ("Finalizar", "green") if es_ultimo else ("Siguiente >>", "blue")
        ctk.CTkButton(frame_botones, text=texto, command=self.siguiente_paso, fg_color=color, font=("Arial", 14, "bold")).pack(side="right")