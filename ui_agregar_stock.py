# ui_agregar_stock.py
import customtkinter as ctk
from tkinter import messagebox, ttk
import database as db

class AgregarStockDialog(ctk.CTkToplevel):
    def __init__(self, parent, callback=None):
        super().__init__(parent)
        self.callback = callback
        self.setup_window()
        self.create_widgets()
        self.load_products()
        
    def setup_window(self):
        self.title("Agregar Stock al Inventario")
        
        # Tamaño responsive
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = min(int(screen_width * 0.50), 570)
        window_height = min(int(screen_height * 0.60), 470)
        
        self.transient(self.master)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        
        # Centrar la ventana
        self.update_idletasks()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        self.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
    def create_widgets(self):
        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        
        # Título
        title_label = ctk.CTkLabel(main_frame, text="📦 Agregar Stock al Inventario", 
                                  font=("Arial", 18, "bold"))
        title_label.grid(row=0, column=0, pady=(10, 20))
        
        # Frame para la lista de productos
        list_frame = ctk.CTkFrame(main_frame)
        list_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(0, weight=1)
        
        # Lista de productos
        ctk.CTkLabel(list_frame, text="Seleccione un producto:", 
                    font=("Arial", 12, "bold")).grid(row=0, column=0, pady=(10, 5), sticky="w")
        
        # Treeview para productos
        columns = ('id', 'nombre', 'stock_actual', 'unidad', 'precio')
        self.products_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=8)
        
        # Configurar columnas
        self.products_tree.heading('id', text='ID')
        self.products_tree.column('id', width=50)
        self.products_tree.heading('nombre', text='Producto')
        self.products_tree.column('nombre', width=200)
        self.products_tree.heading('stock_actual', text='Stock Actual')
        self.products_tree.column('stock_actual', width=100, anchor='center')
        self.products_tree.heading('unidad', text='Unidad')
        self.products_tree.column('unidad', width=80, anchor='center')
        self.products_tree.heading('precio', text='Precio')
        self.products_tree.column('precio', width=100, anchor='e')
        
        self.products_tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(1, weight=1)
        
        # Scrollbar para la lista
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.products_tree.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.products_tree.configure(yscrollcommand=scrollbar.set)
        
        # Frame para entrada de datos
        input_frame = ctk.CTkFrame(main_frame)
        input_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        input_frame.grid_columnconfigure(1, weight=1)
        
        # Cantidad a agregar
        ctk.CTkLabel(input_frame, text="Cantidad a agregar:", 
                    font=("Arial", 12, "bold")).grid(row=0, column=0, padx=(10, 5), pady=10, sticky="w")
        
        self.cantidad_entry = ctk.CTkEntry(input_frame, placeholder_text="Ingrese la cantidad", 
                                         font=("Arial", 12), width=150)
        self.cantidad_entry.grid(row=0, column=1, padx=5, pady=10, sticky="w")
        
        # Observaciones
        ctk.CTkLabel(input_frame, text="Observaciones:", 
                    font=("Arial", 12, "bold")).grid(row=1, column=0, padx=(10, 5), pady=10, sticky="nw")
        
        self.observaciones_text = ctk.CTkTextbox(input_frame, height=60, font=("Arial", 10))
        self.observaciones_text.grid(row=1, column=1, padx=5, pady=10, sticky="ew")
        
        # Botones
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 10))
        buttons_frame.grid_columnconfigure((0, 1), weight=1)
        
        ctk.CTkButton(buttons_frame, text="Agregar Stock", command=self.agregar_stock,
                     fg_color="green", hover_color="darkgreen", height=40,
                     font=("Arial", 12, "bold")).grid(row=0, column=0, padx=5, sticky="ew")
        
        ctk.CTkButton(buttons_frame, text="Cancelar", command=self.destroy,
                     fg_color="gray", hover_color="darkgray", height=40,
                     font=("Arial", 12, "bold")).grid(row=0, column=1, padx=5, sticky="ew")
        
    def load_products(self):
        """Carga los productos del inventario"""
        try:
            # Limpiar la lista
            for item in self.products_tree.get_children():
                self.products_tree.delete(item)
            
            # Obtener productos de la base de datos
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, stock, unit, price FROM inventory ORDER BY name")
            products = cursor.fetchall()
            conn.close()
            
            # Agregar productos a la lista
            for product in products:
                self.products_tree.insert('', 'end', values=(
                    product[0],  # ID
                    product[1],  # Nombre
                    product[2],  # Stock actual
                    product[3],  # Unidad
                    f"${product[4]:.2f}" if product[4] else "$0.00"  # Precio
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar productos: {str(e)}")
    
    def agregar_stock(self):
        """Agrega stock al producto seleccionado"""
        try:
            # Obtener producto seleccionado
            selection = self.products_tree.selection()
            if not selection:
                messagebox.showwarning("Advertencia", "Por favor seleccione un producto.")
                return
            
            # Obtener datos del producto
            item = self.products_tree.item(selection[0])
            product_id = int(item['values'][0])
            product_name = str(item['values'][1])
            current_stock = float(item['values'][2])
            
            # Validar cantidad
            cantidad_str = self.cantidad_entry.get().strip()
            if not cantidad_str:
                messagebox.showwarning("Advertencia", "Por favor ingrese una cantidad.")
                return
            
            try:
                cantidad = float(cantidad_str)
                if cantidad <= 0:
                    messagebox.showwarning("Advertencia", "La cantidad debe ser mayor a 0.")
                    return
            except ValueError:
                messagebox.showerror("Error", "Por favor ingrese una cantidad válida.")
                return
            
            # Obtener observaciones
            observaciones = self.observaciones_text.get("1.0", "end-1c").strip()
            
            # Confirmar operación
            new_stock = current_stock + cantidad
            confirm_msg = f"¿Confirmar agregar {str(cantidad)} unidades a '{product_name}'?\n\n"
            confirm_msg += f"Stock actual: {str(current_stock)}\n"
            confirm_msg += f"Nuevo stock: {str(new_stock)}"
            
            if not messagebox.askyesno("Confirmar", confirm_msg):
                return
            
            # Actualizar stock en la base de datos
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Actualizar el stock
            cursor.execute("UPDATE inventory SET stock = stock + ? WHERE id = ?", (cantidad, product_id))
            
            # Registrar el movimiento en el log (opcional)
            cursor.execute("""
                INSERT INTO stock_movements (product_id, movement_type, quantity, notes, timestamp)
                VALUES (?, 'ADD', ?, ?, datetime('now'))
            """, (product_id, cantidad, observaciones or f"Stock agregado: +{str(cantidad)}"))
            
            conn.commit()
            conn.close()
            
            # Mostrar mensaje de éxito
            messagebox.showinfo("Éxito", f"Stock agregado correctamente.\n\n"
                                        f"Producto: {product_name}\n"
                                        f"Cantidad agregada: {str(cantidad)}\n"
                                        f"Nuevo stock: {str(new_stock)}")
            
            # Limpiar campos
            self.cantidad_entry.delete(0, 'end')
            self.observaciones_text.delete("1.0", "end")
            
            # Recargar lista de productos
            self.load_products()
            
            # Llamar callback para actualizar la interfaz principal
            if self.callback:
                self.callback()
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al agregar stock: {str(e)}")
