# ui_config_porciones.py
import customtkinter as ctk
from tkinter import ttk, messagebox
import database as db

class ConfigPorcionesDialog(ctk.CTkToplevel):
    def __init__(self, master, callback):
        super().__init__(master)
        self.title("Configuración de Porciones y Precios - Arma tu Roll")
        
        # Tamaño responsive
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = min(int(screen_width * 0.75), 950)
        window_height = min(int(screen_height * 0.80), 650)
        
        self.transient(master)
        self.grab_set()
        
        # Centrar ventana
        self.update_idletasks()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.callback = callback
        self.porciones_originales = {}
        self.porciones_modificadas = {}
        self.precios_originales = {}
        self.entries_precios = {}
        
        self.crear_widgets()
        self.cargar_porciones()
        self.cargar_precios()
        
    def crear_widgets(self):
        # Título
        titulo_frame = ctk.CTkFrame(self, fg_color="transparent")
        titulo_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(titulo_frame, text="⚙️ Configuración de Arma tu Roll", 
                    font=("Arial", 24, "bold")).pack(pady=10)
        
        ctk.CTkLabel(titulo_frame, text="Configura porciones de ingredientes y precios por cantidad de piezas", 
                    font=("Arial", 14), text_color="gray").pack()
        
        # Tab view para separar porciones y precios
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Tab 1: Porciones de ingredientes
        tab_porciones = self.tabview.add("🍣 Porciones Ingredientes")
        
        # Frame principal con scroll para porciones (sin límite de altura)
        porciones_scroll = ctk.CTkScrollableFrame(tab_porciones)
        porciones_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Crear tabla de porciones
        self.crear_tabla_porciones(porciones_scroll)
        
        # Tab 2: Precios por cantidad
        tab_precios = self.tabview.add("💰 Precios por Cantidad")
        
        # Frame para precios
        self.crear_tabla_precios(tab_precios)
        
        # Botones de acción (para ambos tabs)
        botones_frame = ctk.CTkFrame(self, fg_color="transparent")
        botones_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(botones_frame, text="💾 Guardar Todo", 
                     command=self.guardar_cambios, fg_color="green", hover_color="darkgreen",
                     font=("Arial", 14, "bold"), height=40).pack(side="right", padx=5)
        
        ctk.CTkButton(botones_frame, text="🔄 Restaurar Originales", 
                     command=self.restaurar_originales, fg_color="orange", hover_color="darkorange",
                     font=("Arial", 14, "bold"), height=40).pack(side="right", padx=5)
        
        ctk.CTkButton(botones_frame, text="❌ Cancelar", 
                     command=self.destroy, fg_color="gray", hover_color="darkgray",
                     font=("Arial", 14, "bold"), height=40).pack(side="left", padx=5)
        
    def crear_tabla_porciones(self, parent):
        # Headers
        headers_frame = ctk.CTkFrame(parent, fg_color="gray20")
        headers_frame.pack(fill="x", pady=(0, 5))
        
        # Configurar columnas
        headers_frame.grid_columnconfigure(0, weight=3)  # Ingrediente
        headers_frame.grid_columnconfigure(1, weight=1)  # Categoría
        headers_frame.grid_columnconfigure(2, weight=1)  # Unidad
        headers_frame.grid_columnconfigure(3, weight=1)  # Porción Actual
        headers_frame.grid_columnconfigure(4, weight=1)  # Nueva Porción
        headers_frame.grid_columnconfigure(5, weight=1)  # Precio
        
        # Headers
        ctk.CTkLabel(headers_frame, text="Ingrediente", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        ctk.CTkLabel(headers_frame, text="Categoría", font=("Arial", 12, "bold")).grid(row=0, column=1, padx=5, pady=10)
        ctk.CTkLabel(headers_frame, text="Unidad", font=("Arial", 12, "bold")).grid(row=0, column=2, padx=5, pady=10)
        ctk.CTkLabel(headers_frame, text="Porción Actual", font=("Arial", 12, "bold")).grid(row=0, column=3, padx=5, pady=10)
        ctk.CTkLabel(headers_frame, text="Nueva Porción", font=("Arial", 12, "bold")).grid(row=0, column=4, padx=5, pady=10)
        ctk.CTkLabel(headers_frame, text="Precio", font=("Arial", 12, "bold")).grid(row=0, column=5, padx=5, pady=10)
        
        # Frame para los ingredientes
        self.ingredientes_frame = ctk.CTkFrame(parent, fg_color="transparent")
        self.ingredientes_frame.pack(fill="both", expand=True)
        
    def cargar_porciones(self):
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Obtener ingredientes del armador de rolls con sus porciones personalizadas
            cursor.execute("""
                SELECT i.name, i.category, i.unit, i.price, 
                       COALESCE(p.portion_size, 
                           CASE i.category
                               WHEN 'Proteina' THEN 40
                               WHEN 'Vegetal' THEN 20
                               WHEN 'Queso' THEN 20
                               WHEN 'Envoltura' THEN 10
                               ELSE 20
                           END) as portion_size
                FROM inventory i
                LEFT JOIN ingredient_portions p ON i.name = p.ingredient_name
                WHERE i.category IN ('Proteina', 'Vegetal', 'Queso', 'Envoltura')
                ORDER BY i.category, i.name
            """)
            
            ingredientes = cursor.fetchall()
            conn.close()
            
            print(f"DEBUG: Cargando {len(ingredientes)} ingredientes desde {db.DB_NAME}")  # Debug
            
            # Limpiar frame anterior
            for widget in self.ingredientes_frame.winfo_children():
                widget.destroy()
            
            # Si no hay ingredientes, mostrar mensaje
            if len(ingredientes) == 0:
                error_label = ctk.CTkLabel(
                    self.ingredientes_frame,
                    text="⚠️ No se encontraron ingredientes en la base de datos.\nPor favor, agregue ingredientes desde el panel de administración.",
                    font=("Arial", 14),
                    text_color="orange"
                )
                error_label.pack(pady=20)
                return
            
            # Crear filas para cada ingrediente
            for i, (nombre, categoria, unidad, precio, porcion) in enumerate(ingredientes):
                self.crear_fila_ingrediente(i, nombre, categoria, unidad, precio, porcion)
                print(f"  - Creando fila {i+1}: {nombre}")  # Debug
            
            # Forzar actualización del layout
            self.ingredientes_frame.update_idletasks()
        except Exception as e:
            print(f"ERROR al cargar porciones: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Error al cargar ingredientes:\n{str(e)}", parent=self)
    
    def crear_fila_ingrediente(self, row, nombre, categoria, unidad, precio, porcion_actual):
        # Frame para la fila
        fila_frame = ctk.CTkFrame(self.ingredientes_frame, fg_color="gray10" if row % 2 == 0 else "gray15")
        fila_frame.pack(fill="x", pady=2)
        
        # Configurar columnas
        fila_frame.grid_columnconfigure(0, weight=3)  # Ingrediente
        fila_frame.grid_columnconfigure(1, weight=1)  # Categoría
        fila_frame.grid_columnconfigure(2, weight=1)  # Unidad
        fila_frame.grid_columnconfigure(3, weight=1)  # Porción Actual
        fila_frame.grid_columnconfigure(4, weight=1)  # Nueva Porción
        fila_frame.grid_columnconfigure(5, weight=1)  # Precio
        
        # Ingrediente
        ctk.CTkLabel(fila_frame, text=nombre, font=("Arial", 11)).grid(row=0, column=0, padx=10, pady=8, sticky="w")
        
        # Categoría
        ctk.CTkLabel(fila_frame, text=categoria, font=("Arial", 10), text_color="cyan").grid(row=0, column=1, padx=5, pady=8)
        
        # Unidad
        ctk.CTkLabel(fila_frame, text=unidad, font=("Arial", 10)).grid(row=0, column=2, padx=5, pady=8)
        
        # Porción Actual
        ctk.CTkLabel(fila_frame, text=f"{porcion_actual}{unidad}", font=("Arial", 10), text_color="lightgreen").grid(row=0, column=3, padx=5, pady=8)
        
        # Nueva Porción (Entry)
        entry_porcion = ctk.CTkEntry(fila_frame, placeholder_text=str(porcion_actual), width=80, height=30)
        entry_porcion.grid(row=0, column=4, padx=5, pady=8)
        entry_porcion.insert(0, str(porcion_actual))
        
        # Precio (manejar None)
        precio_texto = f"${precio:,.0f}" if precio is not None else "N/A"
        ctk.CTkLabel(fila_frame, text=precio_texto, font=("Arial", 10), text_color="yellow").grid(row=0, column=5, padx=5, pady=8)
        
        # Inicializar diccionario si no existe
        if not hasattr(self, 'entries_porciones'):
            self.entries_porciones = {}
        
        # Guardar referencia para acceso posterior
        self.entries_porciones[nombre] = entry_porcion
        
        # Guardar porción original
        self.porciones_originales[nombre] = porcion_actual
        
        # Asegurar que el frame sea visible
        fila_frame.update_idletasks()
    
    def crear_tabla_precios(self, parent):
        """Crea la tabla de precios por cantidad de piezas"""
        # Descripción
        desc_frame = ctk.CTkFrame(parent, fg_color="transparent")
        desc_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(desc_frame, text="💰 Configuración de Precios por Cantidad", 
                    font=("Arial", 20, "bold")).pack(pady=5)
        
        ctk.CTkLabel(desc_frame, text="Define el precio para cada cantidad de piezas de rolls personalizados", 
                    font=("Arial", 12), text_color="gray").pack()
        
        # Frame scrollable para precios (sin límite de altura)
        precios_scroll = ctk.CTkScrollableFrame(parent)
        precios_scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Headers
        headers_frame = ctk.CTkFrame(precios_scroll, fg_color="gray20")
        headers_frame.pack(fill="x", pady=(0, 10))
        headers_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        ctk.CTkLabel(headers_frame, text="🍱 Cantidad de Piezas", font=("Arial", 14, "bold")).grid(row=0, column=0, padx=20, pady=15)
        ctk.CTkLabel(headers_frame, text="💵 Precio Actual", font=("Arial", 14, "bold")).grid(row=0, column=1, padx=20, pady=15)
        ctk.CTkLabel(headers_frame, text="✏️ Nuevo Precio", font=("Arial", 14, "bold")).grid(row=0, column=2, padx=20, pady=15)
        
        # Frame para las filas de precios
        self.precios_frame = ctk.CTkFrame(precios_scroll, fg_color="transparent")
        self.precios_frame.pack(fill="both", expand=True)
    
    def cargar_precios(self):
        """Carga los precios desde la configuración"""
        try:
            # Obtener precios desde la base de datos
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
            
            # Usar precios guardados si existen, sino usar los por defecto
            precios = {**precios_default, **precios_guardados}
            
            print(f"DEBUG: Cargando {len(precios)} precios desde {db.DB_NAME}")  # Debug
            
            # Limpiar frame anterior
            for widget in self.precios_frame.winfo_children():
                widget.destroy()
            
            # Si no hay precios, mostrar mensaje
            if len(precios) == 0:
                error_label = ctk.CTkLabel(
                    self.precios_frame,
                    text="⚠️ No se encontraron precios configurados.",
                    font=("Arial", 14),
                    text_color="orange"
                )
                error_label.pack(pady=20)
                return
            
            # Crear filas para cada cantidad
            cantidades_ordenadas = sorted(precios.keys())
            for i, cantidad in enumerate(cantidades_ordenadas):
                precio_actual = precios[cantidad]
                self.crear_fila_precio(i, cantidad, precio_actual)
                self.precios_originales[cantidad] = precio_actual
        except Exception as e:
            print(f"ERROR al cargar precios: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Error al cargar precios:\n{str(e)}", parent=self)
    
    def crear_fila_precio(self, row, cantidad, precio_actual):
        """Crea una fila para configurar el precio de una cantidad específica"""
        # Frame para la fila
        fila_frame = ctk.CTkFrame(self.precios_frame, fg_color="gray10" if row % 2 == 0 else "gray15", 
                                  corner_radius=10, border_width=2, border_color="gray30")
        fila_frame.pack(fill="x", pady=5, padx=10)
        
        # Configurar columnas
        fila_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Cantidad de piezas
        cantidad_frame = ctk.CTkFrame(fila_frame, fg_color="transparent")
        cantidad_frame.grid(row=0, column=0, padx=20, pady=15)
        
        ctk.CTkLabel(cantidad_frame, text=f"{cantidad} piezas", 
                    font=("Arial", 16, "bold"), text_color="lightblue").pack()
        
        # Precio actual
        precio_frame = ctk.CTkFrame(fila_frame, fg_color="transparent")
        precio_frame.grid(row=0, column=1, padx=20, pady=15)
        
        ctk.CTkLabel(precio_frame, text=f"${precio_actual:,.0f}", 
                    font=("Arial", 16, "bold"), text_color="lightgreen").pack()
        
        # Nuevo precio (Entry)
        entry_frame = ctk.CTkFrame(fila_frame, fg_color="transparent")
        entry_frame.grid(row=0, column=2, padx=20, pady=15)
        
        entry_precio = ctk.CTkEntry(entry_frame, placeholder_text=f"${precio_actual:,.0f}", 
                                    width=150, height=40, font=("Arial", 14))
        entry_precio.pack()
        entry_precio.insert(0, str(int(precio_actual)))
        
        # Guardar referencia
        self.entries_precios[cantidad] = entry_precio
    
    def guardar_cambios(self):
        try:
            # Recopilar cambios de PORCIONES
            cambios_porciones = {}
            for nombre, entry in self.entries_porciones.items():
                try:
                    nueva_porcion = float(entry.get())
                    if nueva_porcion != self.porciones_originales[nombre]:
                        cambios_porciones[nombre] = nueva_porcion
                except ValueError:
                    messagebox.showerror("Error", f"Porción inválida para {nombre}. Debe ser un número.", parent=self)
                    return
            
            # Recopilar cambios de PRECIOS
            cambios_precios = {}
            for cantidad, entry in self.entries_precios.items():
                try:
                    nuevo_precio = float(entry.get())
                    if nuevo_precio != self.precios_originales[cantidad]:
                        cambios_precios[cantidad] = nuevo_precio
                except ValueError:
                    messagebox.showerror("Error", f"Precio inválido para {cantidad} piezas. Debe ser un número.", parent=self)
                    return
            
            # Verificar si hay cambios
            if not cambios_porciones and not cambios_precios:
                messagebox.showinfo("Información", "No hay cambios para guardar.", parent=self)
                return
            
            # Crear mensaje de confirmación
            mensaje_confirmacion = "¿Desea guardar los siguientes cambios?\n\n"
            
            if cambios_porciones:
                mensaje_confirmacion += f"📦 PORCIONES ({len(cambios_porciones)} cambios):\n"
                for nombre, porcion in list(cambios_porciones.items())[:3]:
                    mensaje_confirmacion += f"  • {nombre}: {porcion}\n"
                if len(cambios_porciones) > 3:
                    mensaje_confirmacion += f"  ... y {len(cambios_porciones) - 3} más\n"
                mensaje_confirmacion += "\n"
            
            if cambios_precios:
                mensaje_confirmacion += f"💰 PRECIOS ({len(cambios_precios)} cambios):\n"
                for cantidad, precio in cambios_precios.items():
                    mensaje_confirmacion += f"  • {cantidad} piezas: ${precio:,.0f}\n"
            
            # Confirmar cambios
            if not messagebox.askyesno("Confirmar Cambios", mensaje_confirmacion, parent=self):
                return
            
            # Guardar cambios en la base de datos
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Guardar PORCIONES
            ingredientes_actualizados = 0
            for nombre, nueva_porcion in cambios_porciones.items():
                cursor.execute("SELECT id FROM ingredient_portions WHERE ingredient_name = ?", (nombre,))
                if cursor.fetchone():
                    cursor.execute("""
                        UPDATE ingredient_portions 
                        SET portion_size = ?, updated_at = CURRENT_TIMESTAMP 
                        WHERE ingredient_name = ?
                    """, (nueva_porcion, nombre))
                else:
                    cursor.execute("""
                        INSERT INTO ingredient_portions (ingredient_name, portion_size) 
                        VALUES (?, ?)
                    """, (nombre, nueva_porcion))
                ingredientes_actualizados += 1
            
            # Guardar PRECIOS
            precios_actualizados = 0
            for cantidad, nuevo_precio in cambios_precios.items():
                clave = f"precio_piezas_{cantidad}"
                cursor.execute("SELECT clave FROM configuracion WHERE clave = ?", (clave,))
                if cursor.fetchone():
                    cursor.execute("UPDATE configuracion SET valor = ? WHERE clave = ?", (str(nuevo_precio), clave))
                else:
                    cursor.execute("INSERT INTO configuracion (clave, valor) VALUES (?, ?)", (clave, str(nuevo_precio)))
                precios_actualizados += 1
            
            conn.commit()
            conn.close()
            
            # Mensaje de éxito
            mensaje_exito = "✅ Cambios guardados exitosamente:\n\n"
            if ingredientes_actualizados > 0:
                mensaje_exito += f"📦 {ingredientes_actualizados} porciones actualizadas\n"
            if precios_actualizados > 0:
                mensaje_exito += f"💰 {precios_actualizados} precios actualizados\n"
            
            messagebox.showinfo("Éxito", mensaje_exito, parent=self)
            
            # Llamar callback para actualizar el sistema principal
            if self.callback:
                self.callback({'porciones': cambios_porciones, 'precios': cambios_precios})
            
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar cambios: {str(e)}", parent=self)
    
    def restaurar_originales(self):
        if messagebox.askyesno("Restaurar", "¿Restaurar todas las porciones y precios a sus valores originales?", parent=self):
            # Restaurar porciones
            for nombre, entry in self.entries_porciones.items():
                entry.delete(0, 'end')
                entry.insert(0, str(self.porciones_originales[nombre]))
            
            # Restaurar precios
            for cantidad, entry in self.entries_precios.items():
                entry.delete(0, 'end')
                entry.insert(0, str(int(self.precios_originales[cantidad])))
