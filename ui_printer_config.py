# ui_printer_config.py
import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox
import database as db
import printer_utils

class PrinterConfigDialog(ctk.CTkToplevel):
    def __init__(self, parent, callback=None):
        super().__init__(parent)
        self.callback = callback
        self.setup_window()
        self.create_widgets()
        self.load_available_printers()
        self.load_current_config()
        
    def setup_window(self):
        self.title("Configuración de Impresoras")
        self.geometry("700x600")
        self.transient(self.master)
        self.grab_set()
        self.resizable(True, True)
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (700 // 2)
        y = (self.winfo_screenheight() // 2) - (600 // 2)
        self.geometry(f"700x600+{x}+{y}")
        
    def create_widgets(self):
        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame, 
            text="🖨️ Configuración de Impresoras", 
            font=("Arial", 18, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Frame para impresora de caja
        caja_frame = ctk.CTkFrame(main_frame)
        caja_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            caja_frame, 
            text="💰 Impresora de Caja (Recibos)", 
            font=("Arial", 14, "bold")
        ).pack(pady=(10, 5))
        
        ctk.CTkLabel(
            caja_frame, 
            text="Seleccione la impresora para imprimir recibos de venta:"
        ).pack(pady=(0, 10))
        
        self.caja_combo = ctk.CTkComboBox(
            caja_frame, 
            values=["Cargando impresoras..."],
            state="readonly",
            width=400
        )
        self.caja_combo.pack(pady=(0, 10))
        
        # Frame para impresora de cocina
        cocina_frame = ctk.CTkFrame(main_frame)
        cocina_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkLabel(
            cocina_frame, 
            text="👨‍🍳 Impresora de Cocina (Comandas)", 
            font=("Arial", 14, "bold")
        ).pack(pady=(10, 5))
        
        ctk.CTkLabel(
            cocina_frame, 
            text="Seleccione la impresora para imprimir comandas de cocina:"
        ).pack(pady=(0, 10))
        
        self.cocina_combo = ctk.CTkComboBox(
            cocina_frame, 
            values=["Cargando impresoras..."],
            state="readonly",
            width=400
        )
        self.cocina_combo.pack(pady=(0, 10))
        
        # Botones de prueba
        test_frame = ctk.CTkFrame(main_frame)
        test_frame.pack(fill="x", pady=(0, 15))
        
        # Primera fila de botones
        test_row1 = ctk.CTkFrame(test_frame, fg_color="transparent")
        test_row1.pack(fill="x", pady=5)
        
        ctk.CTkButton(
            test_row1,
            text="🧪 Probar Impresoras",
            command=self.test_printers,
            height=40,
            font=("Arial", 12, "bold")
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            test_row1,
            text="📄 Probar Recibo Completo",
            command=self.test_full_receipt,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color="green",
            hover_color="darkgreen"
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        # Segunda fila de botones
        test_row2 = ctk.CTkFrame(test_frame, fg_color="transparent")
        test_row2.pack(fill="x", pady=5)
        
        ctk.CTkButton(
            test_row2,
            text="🔍 Debug Config",
            command=self.debug_config,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color="orange",
            hover_color="darkorange"
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            test_row2,
            text="🔤 Probar Acentos",
            command=self.test_accents,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color="purple",
            hover_color="#6a1b9a"
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            test_row2,
            text="🍣 Probar Ingredientes",
            command=self.test_ingredients,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color="brown",
            hover_color="#8B4513"
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        ctk.CTkButton(
            test_row2,
            text="📋 Probar Comanda",
            command=self.test_kitchen_order,
            height=40,
            font=("Arial", 12, "bold"),
            fg_color="darkgreen",
            hover_color="#006400"
        ).pack(side="left", padx=5, expand=True, fill="x")
        
        # Botones de acción
        buttons_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(20, 0))
        
        ctk.CTkButton(
            buttons_frame,
            text="Guardar",
            command=self.save_config,
            height=45,
            font=("Arial", 14, "bold"),
            fg_color="green",
            hover_color="darkgreen"
        ).pack(side="right", padx=(10, 0), expand=True, fill="x")
        
        ctk.CTkButton(
            buttons_frame,
            text="Cancelar",
            command=self.destroy,
            height=45,
            font=("Arial", 14, "bold"),
            fg_color="gray",
            hover_color="darkgray"
        ).pack(side="right", padx=(0, 10), expand=True, fill="x")
        
    def load_available_printers(self):
        """Carga las impresoras disponibles del sistema"""
        try:
            printers = printer_utils.get_printers()
            if not printers:
                printers = ["No se encontraron impresoras"]
                messagebox.showwarning("Advertencia", "No se encontraron impresoras en el sistema.")
            
            # Actualizar combos
            self.caja_combo.configure(values=printers)
            self.cocina_combo.configure(values=printers)
            
            if printers != ["No se encontraron impresoras"]:
                self.caja_combo.set(printers[0] if printers else "")
                self.cocina_combo.set(printers[0] if printers else "")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar impresoras: {str(e)}")
            self.caja_combo.configure(values=["Error al cargar"])
            self.cocina_combo.configure(values=["Error al cargar"])
    
    def load_current_config(self):
        """Carga la configuración actual de la base de datos"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Cargar configuración de impresoras
            cursor.execute("SELECT valor FROM configuracion WHERE clave = 'impresora_caja'")
            result = cursor.fetchone()
            if result:
                print(f"DEBUG: Configuración cargada - Caja: {result[0]}")
                if result[0] in self.caja_combo.cget("values"):
                    self.caja_combo.set(result[0])
                    print(f"DEBUG: Impresora de caja establecida: {result[0]}")
                else:
                    print(f"DEBUG: Impresora de caja '{result[0]}' no está en la lista disponible")
            
            cursor.execute("SELECT valor FROM configuracion WHERE clave = 'impresora_cocina'")
            result = cursor.fetchone()
            if result:
                print(f"DEBUG: Configuración cargada - Cocina: {result[0]}")
                if result[0] in self.cocina_combo.cget("values"):
                    self.cocina_combo.set(result[0])
                    print(f"DEBUG: Impresora de cocina establecida: {result[0]}")
                else:
                    print(f"DEBUG: Impresora de cocina '{result[0]}' no está en la lista disponible")
            
            conn.close()
            
        except Exception as e:
            print(f"Error cargando configuración: {e}")
    
    def save_config(self):
        """Guarda la configuración en la base de datos"""
        try:
            caja_printer = self.caja_combo.get()
            cocina_printer = self.cocina_combo.get()
            
            print(f"DEBUG: Valores obtenidos - Caja: '{caja_printer}', Cocina: '{cocina_printer}'")
            
            if not caja_printer or not cocina_printer:
                messagebox.showerror("Error", "Debe seleccionar ambas impresoras.")
                return
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Verificar que la tabla existe
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='configuracion'")
            table_exists = cursor.fetchone()
            print(f"DEBUG: Tabla configuracion existe: {table_exists is not None}")
            
            # Guardar configuración de impresoras
            cursor.execute("""
                INSERT OR REPLACE INTO configuracion (clave, valor) 
                VALUES ('impresora_caja', ?)
            """, (caja_printer,))
            print(f"DEBUG: Insertado impresora_caja: {caja_printer}")
            
            cursor.execute("""
                INSERT OR REPLACE INTO configuracion (clave, valor) 
                VALUES ('impresora_cocina', ?)
            """, (cocina_printer,))
            print(f"DEBUG: Insertado impresora_cocina: {cocina_printer}")
            
            conn.commit()
            print("DEBUG: Commit realizado")
            
            # Verificar que se guardó correctamente
            cursor.execute("SELECT clave, valor FROM configuracion WHERE clave IN ('impresora_caja', 'impresora_cocina')")
            saved_configs = cursor.fetchall()
            print(f"DEBUG: Configuraciones guardadas: {saved_configs}")
            
            conn.close()
            
            print(f"DEBUG: Configuración guardada - Caja: {caja_printer}, Cocina: {cocina_printer}")
            
            messagebox.showinfo("Éxito", "Configuración de impresoras guardada correctamente.")
            
            if self.callback:
                self.callback()
            
            self.destroy()
            
        except Exception as e:
            print(f"DEBUG: Error al guardar: {e}")
            messagebox.showerror("Error", f"Error al guardar configuración: {str(e)}")
    
    def test_printers(self):
        """Prueba las impresoras seleccionadas"""
        try:
            caja_printer = self.caja_combo.get()
            cocina_printer = self.cocina_combo.get()
            
            if not caja_printer or not cocina_printer:
                messagebox.showerror("Error", "Debe seleccionar ambas impresoras.")
                return
            
            # Crear texto de prueba
            from datetime import datetime
            test_text = f"""
=== PRUEBA DE IMPRESORA ===
Impresora: {caja_printer}
Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}
========================

Este es un texto de prueba para verificar
que la impresora funciona correctamente.

¡Prueba exitosa!
========================
            """
            
            # Importar función de impresión
            from print_utils import print_text
            
            # Probar impresora de caja
            success_caja = print_text(test_text, caja_printer)
            
            # Probar impresora de cocina
            success_cocina = print_text(test_text, cocina_printer)
            
            if success_caja and success_cocina:
                messagebox.showinfo("Éxito", "Ambas impresoras funcionan correctamente.")
            elif success_caja:
                messagebox.showwarning("Parcial", "La impresora de caja funciona, pero hay problemas con la de cocina.")
            elif success_cocina:
                messagebox.showwarning("Parcial", "La impresora de cocina funciona, pero hay problemas con la de caja.")
            else:
                messagebox.showerror("Error", "No se pudo imprimir en ninguna impresora.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al probar impresoras: {str(e)}")
    
    def test_full_receipt(self):
        """Prueba la impresión de un recibo y comanda completos con datos de ejemplo"""
        try:
            caja_printer = self.caja_combo.get()
            cocina_printer = self.cocina_combo.get()
            
            if not caja_printer or not cocina_printer:
                messagebox.showerror("Error", "Debe seleccionar ambas impresoras.")
                return
            
            from printing import print_receipt, print_kitchen_order
            
            # Crear datos de venta de ejemplo
            sale_details = {
                'id_venta': 12345,
                'cliente': 'Cliente de Prueba',
                'comentarios': 'Pedido de prueba para verificar impresión',
                'detalle': [
                    {
                        'nombre': 'Roll Personalizado',
                        'cantidad': 2,
                        'precio_unitario': 2500.0,
                        'total': 5000.0,
                        'custom_data': {
                            'lotes': [
                                {
                                    'numero': 1,
                                    'piezas': 2,
                                    'ingredientes': 'Salmón, Queso Crema, Palta, Cebollín'
                                }
                            ],
                            'sameIngredients': True
                        }
                    },
                    {
                        'nombre': 'Pollo Teriyaki',
                        'cantidad': 1,
                        'precio_unitario': 2000.0,
                        'total': 2000.0,
                        'receta': [
                            {'nombre': 'Pollo', 'cantidad': 40, 'unidad': 'gr'},
                            {'nombre': 'Queso Crema', 'cantidad': 20, 'unidad': 'gr'},
                            {'nombre': 'Cebollín', 'cantidad': 10, 'unidad': 'gr'}
                        ]
                    }
                ],
                'total': 7000.0,
                'pagos': [
                    {'method': 'Efectivo', 'amount': 3000.0},
                    {'method': 'Tarjeta de Debito', 'amount': 4000.0}
                ]
            }
            
            # Configuración de impresoras
            config = {
                'cash_register_printer': caja_printer,
                'kitchen_printer': cocina_printer
            }
            
            # Imprimir documentos
            success_receipt = print_receipt(sale_details, config)
            success_kitchen = print_kitchen_order(sale_details, config)
            
            if success_receipt and success_kitchen:
                messagebox.showinfo("Éxito", "Recibo y comanda de prueba impresos correctamente.")
            elif success_receipt:
                messagebox.showwarning("Parcial", "Recibo impreso correctamente, pero hubo problemas con la comanda.")
            elif success_kitchen:
                messagebox.showwarning("Parcial", "Comanda impresa correctamente, pero hubo problemas con el recibo.")
            else:
                messagebox.showerror("Error", "No se pudo imprimir ningún documento.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al probar impresión completa: {str(e)}")
    
    def debug_config(self):
        """Muestra información de debug sobre la configuración"""
        try:
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Obtener todas las configuraciones
            cursor.execute("SELECT clave, valor FROM configuracion")
            configs = cursor.fetchall()
            
            # Obtener impresoras disponibles
            available_printers = self.caja_combo.cget("values")
            
            # Obtener valores actuales de los combos
            current_caja = self.caja_combo.get()
            current_cocina = self.cocina_combo.get()
            
            debug_info = f"""DEBUG - Configuración de Impresoras:

Configuraciones en BD:
"""
            for clave, valor in configs:
                debug_info += f"  {clave}: {valor}\n"
            
            debug_info += f"""
Impresoras disponibles:
"""
            for printer in available_printers:
                debug_info += f"  - {printer}\n"
            
            debug_info += f"""
Valores actuales en UI:
  Caja: {current_caja}
  Cocina: {current_cocina}
"""
            
            conn.close()
            
            # Mostrar en una ventana de debug
            debug_window = ctk.CTkToplevel(self)
            debug_window.title("Debug - Configuración de Impresoras")
            debug_window.geometry("600x400")
            
            text_widget = ctk.CTkTextbox(debug_window)
            text_widget.pack(fill="both", expand=True, padx=10, pady=10)
            text_widget.insert("1.0", debug_info)
            text_widget.configure(state="disabled")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error en debug: {str(e)}")
    
    def test_accents(self):
        """Prueba la impresión con acentos y caracteres especiales"""
        try:
            caja_printer = self.caja_combo.get()
            cocina_printer = self.cocina_combo.get()
            
            if not caja_printer or not cocina_printer:
                messagebox.showerror("Error", "Debe seleccionar ambas impresoras.")
                return
            
            from printing import print_receipt, print_kitchen_order
            
            # Crear datos de venta con acentos y caracteres especiales
            sale_details = {
                'id_venta': 99999,
                'cliente': 'José María González',
                'comentarios': 'Sin cebollín, con extra de queso crema',
                'detalle': [
                    {
                        'nombre': 'Roll de Salmón Teriyaki',
                        'cantidad': 1,
                        'precio_unitario': 2500.0,
                        'total': 2500.0,
                        'custom_data': {
                            'lotes': [
                                {
                                    'numero': 1,
                                    'piezas': 1,
                                    'ingredientes': 'Salmon, Queso Crema, Cebollin, Sesamo, Alga Nori, Tempura'
                                }
                            ],
                            'sameIngredients': True
                        }
                    },
                    {
                        'nombre': 'Pollo Teriyaki Especial',
                        'cantidad': 2,
                        'precio_unitario': 2000.0,
                        'total': 4000.0,
                        'receta': [
                            {'nombre': 'Pollo', 'cantidad': 40, 'unidad': 'gr'},
                            {'nombre': 'Queso Crema', 'cantidad': 20, 'unidad': 'gr'},
                            {'nombre': 'Cebollín', 'cantidad': 10, 'unidad': 'gr'},
                            {'nombre': 'Sésamo', 'cantidad': 5, 'unidad': 'gr'}
                        ]
                    }
                ],
                'total': 6500.0,
                'pagos': [
                    {'method': 'Efectivo', 'amount': 2500.0},
                    {'method': 'Transferencia', 'amount': 4000.0}
                ]
            }
            
            # Configuración de impresoras
            config = {
                'cash_register_printer': caja_printer,
                'kitchen_printer': cocina_printer
            }
            
            # Imprimir documentos
            success_receipt = print_receipt(sale_details, config)
            success_kitchen = print_kitchen_order(sale_details, config)
            
            if success_receipt and success_kitchen:
                messagebox.showinfo("Éxito", "Tickets de prueba con acentos impresos correctamente.\n\nVerifica que los acentos se muestren correctamente en la impresora.")
            elif success_receipt:
                messagebox.showwarning("Parcial", "Recibo impreso, pero hubo problemas con la comanda.")
            elif success_kitchen:
                messagebox.showwarning("Parcial", "Comanda impresa, pero hubo problemas con el recibo.")
            else:
                messagebox.showerror("Error", "No se pudo imprimir ningún documento.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al probar acentos: {str(e)}")
    
    def test_ingredients(self):
        """Prueba la impresión con diferentes formatos de ingredientes"""
        try:
            caja_printer = self.caja_combo.get()
            cocina_printer = self.cocina_combo.get()
            
            if not caja_printer or not cocina_printer:
                messagebox.showerror("Error", "Debe seleccionar ambas impresoras.")
                return
            
            from printing import print_receipt, print_kitchen_order
            
            # Crear datos de venta con diferentes tipos de ingredientes
            sale_details = {
                'id_venta': 88888,
                'cliente': 'Cliente de Prueba',
                'comentarios': 'Prueba de formato de ingredientes',
                'detalle': [
                    {
                        'nombre': 'Roll Personalizado - Ingredientes Iguales',
                        'cantidad': 1,
                        'precio_unitario': 3000.0,
                        'total': 3000.0,
                        'custom_data': {
                            'lotes': [
                                {
                                    'numero': 1,
                                    'piezas': 1,
                                    'ingredientes': 'Salmon, Queso Crema, Cebollin, Sesamo, Alga Nori, Tempura'
                                }
                            ],
                            'sameIngredients': True
                        }
                    },
                    {
                        'nombre': 'Roll Personalizado - Ingredientes Diferentes',
                        'cantidad': 1,
                        'precio_unitario': 2500.0,
                        'total': 2500.0,
                        'custom_data': {
                            'lotes': [
                                {
                                    'numero': 1,
                                    'piezas': 1,
                                    'ingredientes': 'Pollo, Queso Crema, Lechuga, Tomate, Tempura'
                                },
                                {
                                    'numero': 2,
                                    'piezas': 1,
                                    'ingredientes': 'Atun, Aguacate, Cebolla, Pepino, Salsa Teriyaki'
                                },
                                {
                                    'numero': 3,
                                    'piezas': 1,
                                    'ingredientes': 'Salmon, Queso Crema, Cebollin, Sesamo, Alga Nori'
                                }
                            ],
                            'sameIngredients': False
                        }
                    },
                    {
                        'nombre': 'Producto Regular con Receta',
                        'cantidad': 1,
                        'precio_unitario': 2000.0,
                        'total': 2000.0,
                        'receta': [
                            {'nombre': 'Pollo', 'cantidad': 40, 'unidad': 'gr'},
                            {'nombre': 'Queso Crema', 'cantidad': 20, 'unidad': 'gr'},
                            {'nombre': 'Cebollin', 'cantidad': 10, 'unidad': 'gr'}
                        ]
                    }
                ],
                'total': 8000.0,
                'pagos': [
                    {'method': 'Efectivo', 'amount': 8000.0}
                ]
            }
            
            # Configuración de impresoras
            config = {
                'cash_register_printer': caja_printer,
                'kitchen_printer': cocina_printer
            }
            
            # Imprimir documentos
            success_receipt = print_receipt(sale_details, config)
            success_kitchen = print_kitchen_order(sale_details, config)
            
            if success_receipt and success_kitchen:
                messagebox.showinfo("Éxito", "Tickets de prueba de ingredientes impresos correctamente.\n\nVerifica que:\n- En el recibo: ingredientes listados como recetas\n- En la comanda: formato Grp1: ingrediente1, ingrediente2, ingrediente3")
            elif success_receipt:
                messagebox.showwarning("Parcial", "Recibo impreso, pero hubo problemas con la comanda.")
            elif success_kitchen:
                messagebox.showwarning("Parcial", "Comanda impresa, pero hubo problemas con el recibo.")
            else:
                messagebox.showerror("Error", "No se pudo imprimir ningún documento.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al probar ingredientes: {str(e)}")
    
    def test_kitchen_order(self):
        """Prueba específicamente el formato de comanda de cocina"""
        try:
            cocina_printer = self.cocina_combo.get()
            
            if not cocina_printer:
                messagebox.showerror("Error", "Debe seleccionar una impresora de cocina.")
                return
            
            from printing import print_kitchen_order
            
            # Crear datos de venta específicos para probar el formato de comanda
            sale_details = {
                'id_venta': 99999,
                'cliente': 'Cliente de Prueba Comanda',
                'comentarios': 'Prueba de formato de comanda',
                'detalle': [
                    {
                        'nombre': 'Roll Pers. (20 pz) [Grp 1: Salmon, Cebollin, Queso Crema, Nori | Grp 2: Camaron, Choclito, Queso Crema, Sesamo]',
                        'cantidad': 1,
                        'precio_unitario': 3000.0,
                        'total': 3000.0,
                        'custom_data': {
                            'lotes': [
                                {
                                    'numero': 1,
                                    'piezas': 10,
                                    'ingredientes': 'Salmon, Cebollin, Queso Crema, Nori'
                                },
                                {
                                    'numero': 2,
                                    'piezas': 10,
                                    'ingredientes': 'Camaron, Choclito, Queso Crema, Sesamo'
                                }
                            ],
                            'sameIngredients': False
                        }
                    }
                ],
                'total': 3000.0,
                'pagos': [
                    {'method': 'Efectivo', 'amount': 3000.0}
                ]
            }
            
            # Configuración de impresoras
            config = {
                'kitchen_printer': cocina_printer
            }
            
            # Imprimir solo la comanda
            success_kitchen = print_kitchen_order(sale_details, config)
            
            if success_kitchen:
                messagebox.showinfo("Éxito", "Comanda de prueba impresa correctamente.\n\nVerifica que se muestre:\nGrp1: Salmon, Cebollin, Queso Crema, Nori\nGrp2: Camaron, Choclito, Queso Crema, Sesamo")
            else:
                messagebox.showerror("Error", "No se pudo imprimir la comanda.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al probar comanda: {str(e)}")
