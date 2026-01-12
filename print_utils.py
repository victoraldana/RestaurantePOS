import os
import tempfile
import subprocess
import sys
from datetime import datetime
import database as db
import unicodedata
import re

def center_text(text, width):
    """Center text within a given width"""
    if not text:
        return ""
    return text.center(width)

def sanitize_text(text):
    """Remove accents and special characters that might cause printing issues"""
    if not text:
        return ""
    
    # Remove accents and diacritics
    text = unicodedata.normalize('NFD', text)
    text = ''.join(char for char in text if unicodedata.category(char) != 'Mn')
    
    # Replace specific problematic characters
    replacements = {
        'ñ': 'n', 'Ñ': 'N',
        'ü': 'u', 'Ü': 'U',
        '¿': '?', '¡': '!',
        '°': 'o', 'º': 'o', 'ª': 'a',
        '"': '"', '"': '"', ''': "'", ''': "'",
        '–': '-', '—': '-',
        '…': '...',
        '€': 'EUR',
        '©': '(c)', '®': '(R)', '™': '(TM)',
        '½': '1/2', '¼': '1/4', '¾': '3/4',
        '×': 'x', '÷': '/'
    }
    
    for old_char, new_char in replacements.items():
        text = text.replace(old_char, new_char)
    
    # Remove any remaining non-ASCII characters that might cause issues
    text = re.sub(r'[^\x00-\x7F]+', '?', text)
    
    # Clean up multiple spaces and newlines
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    return text

def get_printer_config():
    """Get printer configuration from database"""
    try:
        impresora_caja = db.get_config_value('impresora_caja', 'Microsoft Print to PDF')
        impresora_cocina = db.get_config_value('impresora_cocina', 'Microsoft Print to PDF')
        empresa_nombre = db.get_config_value('empresa_nombre', 'Sushi Control')
        empresa_telefono = db.get_config_value('empresa_telefono', '0414-1234567')
        empresa_direccion = db.get_config_value('empresa_direccion', 'Av. Principal, Local 123')
        
        return {
            'impresora_caja': impresora_caja,
            'impresora_cocina': impresora_cocina,
            'empresa_nombre': empresa_nombre,
            'empresa_telefono': empresa_telefono,
            'empresa_direccion': empresa_direccion
        }
    except Exception as e:
        print(f"Error getting printer config: {e}")
        return {
            'impresora_caja': 'Microsoft Print to PDF',
            'impresora_cocina': 'Microsoft Print to PDF',
            'empresa_nombre': 'Sushi Control',
            'empresa_telefono': '0414-1234567',
            'empresa_direccion': 'Av. Principal, Local 123'
        }

def print_text(text, printer_name):
    """Print text directly to specified thermal printer using RAW mode"""
    try:
        if sys.platform == "win32":
            # Use win32print for direct RAW printing to thermal printers
            try:
                import win32print
                
                # Open printer
                hprinter = win32print.OpenPrinter(printer_name)
                
                try:
                    # Start document in RAW mode (better for thermal printers)
                    job_info = ("Sushi Control Print", None, "RAW")
                    job_id = win32print.StartDocPrinter(hprinter, 1, job_info)
                    
                    try:
                        win32print.StartPagePrinter(hprinter)
                        
                        # Send text as raw data (perfect for thermal printers)
                        text_bytes = text.encode('utf-8', errors='replace')
                        win32print.WritePrinter(hprinter, text_bytes)
                        
                        win32print.EndPagePrinter(hprinter)
                        
                    finally:
                        win32print.EndDocPrinter(hprinter)
                    
                    print(f"Print job sent directly to {printer_name} (RAW mode)")
                    return True
                    
                finally:
                    win32print.ClosePrinter(hprinter)
                    
            except ImportError:
                print("win32print not available, using alternative method")
                return print_text_alternative(text, printer_name)
            except Exception as e:
                print(f"Error with win32print: {e}")
                return print_text_alternative(text, printer_name)
        else:
            # For Linux/Mac - use lp with proper formatting
            subprocess.run(['lp', '-d', printer_name], input=text, text=True, check=True)
            print(f"Print job sent to {printer_name}")
            return True
            
    except Exception as e:
        print(f"Error printing to {printer_name}: {e}")
        return False

def print_text_alternative(text, printer_name):
    """Alternative printing method for when win32print is not available"""
    try:
        # Try direct copy to printer port (no temporary files)
        try:
            # Use Windows copy command to printer port
            subprocess.run(['copy', 'CON', f'\\\\.\\{printer_name}'], 
                          input=text, text=True, shell=True, check=True)
            print(f"Print job sent to {printer_name} (direct copy)")
            return True
        except subprocess.CalledProcessError:
            # If direct copy fails, try echo command
            try:
                subprocess.run(['echo', text, '>', f'\\\\.\\{printer_name}'], 
                              shell=True, check=True)
                print(f"Print job sent to {printer_name} (echo method)")
                return True
            except subprocess.CalledProcessError:
                # Final fallback - just log the text (no file creation)
                print(f"Could not print to {printer_name}. Text content:")
                print("=" * 40)
                print(text)
                print("=" * 40)
                return False
                
    except Exception as e:
        print(f"Error in alternative printing: {e}")
        print("Text content:")
        print(text)
        return False

def print_kitchen_order(venta):
    """Print kitchen order (comanda de cocina) for 58mm thermal printer"""
    config = get_printer_config()
    
    # Format kitchen order for 58mm paper (40 characters wide like printing.py)
    line_width = 40
    
    text = f"\n---  COMANDA COCINA ---\n"
    
    order_id = venta.id
    current_time = datetime.now().strftime('%d/%m/%Y %H:%M')
    text += f"ORDEN: #{order_id:06d}       {current_time}\n"
    
    cliente_nombre = sanitize_text(venta.cliente.nombre if venta.cliente else 'Consumo Local')
    text += f"CLIENTE: {cliente_nombre}\n"
    
    text += "-" * line_width + "\n"
    
    # Add items (without prices for kitchen)
    for item in venta.items:
        qty = item.cantidad
        name = sanitize_text(item.nombre)
        
        # Mostrar producto con cantidad
        text += f"\n({qty}) {name}\n"
        
        # Add recipe details for regular products
        if item.producto_id and item.producto and item.producto.recetas:
            text += f"   Receta:\n"
            for receta_item in item.producto.recetas:
                insumo_nombre = sanitize_text(receta_item.insumo.nombre)
                cantidad = receta_item.cantidad
                unidad = sanitize_text(receta_item.insumo.unidad_medida)
                text += f"   - {insumo_nombre}: {cantidad} {unidad}\n"
        
        # Add custom roll details if applicable
        elif not item.producto_id and hasattr(item, 'custom_data') and item.custom_data:
                custom_data = item.custom_data if isinstance(item.custom_data, dict) else {}
                
                # Check if we have lot information
                if custom_data.get('lotes'):
                    # Check if all ingredients are the same
                    if custom_data.get('sameIngredients', False):
                        # Show only first lot ingredients for all pieces
                        first_lote = custom_data['lotes'][0]
                        text += f"   Ingredientes para todas las {item.piezas} piezas:\n"
                        if first_lote.get('ingredientes'):
                            ingredients_list = [sanitize_text(ing.strip()) for ing in first_lote['ingredientes'].split(',')]
                            for ing in ingredients_list:
                                text += f"   - {ing}\n"
                    else:
                        # Show different ingredients per lot
                        text += f"   Lotes ({item.piezas} piezas):\n"
                        for lote in custom_data['lotes']:
                            text += f"   Lote {lote['numero']} ({lote['piezas']} piezas):\n"
                            if lote.get('ingredientes'):
                                ingredients_list = [sanitize_text(ing.strip()) for ing in lote['ingredientes'].split(',')]
                                for ing in ingredients_list:
                                    text += f"     - {ing}\n"
                elif custom_data.get('ingredients'):
                    # Fallback for old format
                    ingredients_str = custom_data['ingredients']
                    if ingredients_str:
                        text += f"   Ingredientes:\n"
                        ingredients_list = [sanitize_text(ing.strip()) for ing in ingredients_str.split(',')]
                        for ing in ingredients_list:
                            text += f"   - {ing}\n"
        
        text += "\n"  # Space between items
    
    text += "-" * line_width + "\n"
    
    # Add comments
    comentario = sanitize_text(venta.comentario or 'Ninguno')
    if len(comentario) > 35:
        comentario = comentario[:32] + "..."
    
    text += f"COMENTARIOS: {comentario}\n"
    
    # Print to kitchen printer
    return print_text(text, config['impresora_cocina'])

def print_receipt(venta):
    """Print customer receipt (recibo de caja) for 58mm thermal printer"""
    config = get_printer_config()
    
    # Format receipt for 58mm paper (40 characters wide like printing.py)
    line_width = 40
    
    # Calculate totals (no taxes)
    subtotal = venta.total
    total = venta.total
    
    # Header
    text = f"RECIBO DE VENTA\n"
    text += f"Venta #: {venta.id:06d}\n"
    text += f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
    
    cliente_nombre = sanitize_text(venta.cliente.nombre if venta.cliente else 'Consumo Local')
    text += f"Cliente: {cliente_nombre}\n"
    
    # Add general comments if they exist
    if venta.comentario:
        text += f"Comentarios: {sanitize_text(venta.comentario)}\n"
    
    text += "-" * line_width + "\n"
    
    # Product header
    text += "{:<19} {:>4} {:>7} {:>8}\n".format("Producto", "Cant", "P.U.", "Total")
    text += "-" * line_width + "\n"
    
    # Add items
    for item in venta.items:
        name = sanitize_text(item.nombre)
        qty = item.cantidad
        unit_price = item.precio
        total_price = item.precio * item.cantidad
        
        # Mostrar producto completo con detalles
        text += f"\n{name}\n"
        text += f"  Cantidad: {qty} x ${unit_price:.2f} = ${total_price:.2f}\n"
        
        # Add recipe details for regular products
        if item.producto_id and item.producto and item.producto.recetas:
            text += f"  Receta:\n"
            for receta_item in item.producto.recetas:
                insumo_nombre = sanitize_text(receta_item.insumo.nombre)
                cantidad = receta_item.cantidad
                unidad = sanitize_text(receta_item.insumo.unidad_medida)
                text += f"    - {insumo_nombre}: {cantidad} {unidad}\n"
        
        # Add custom roll details if applicable (same format as kitchen order)
        elif not item.producto_id and hasattr(item, 'custom_data') and item.custom_data:
            custom_data = item.custom_data if isinstance(item.custom_data, dict) else {}
            
            # Check if we have lot information
            if custom_data.get('lotes'):
                # Check if all ingredients are the same
                if custom_data.get('sameIngredients', False):
                    # Show only first lot ingredients for all pieces
                    first_lote = custom_data['lotes'][0]
                    text += f"  Ingredientes para todas las {item.piezas} piezas:\n"
                    if first_lote.get('ingredientes'):
                        ingredients_list = [sanitize_text(ing.strip()) for ing in first_lote['ingredientes'].split(',')]
                        for ing in ingredients_list:
                            text += f"    - {ing}\n"
                else:
                    # Show different ingredients per lot
                    text += f"  Lotes ({item.piezas} piezas):\n"
                    for lote in custom_data['lotes']:
                        text += f"  Lote {lote['numero']} ({lote['piezas']} piezas):\n"
                        if lote.get('ingredientes'):
                            ingredients_list = [sanitize_text(ing.strip()) for ing in lote['ingredientes'].split(',')]
                            for ing in ingredients_list:
                                text += f"    - {ing}\n"
            elif custom_data.get('ingredients'):
                # Fallback for old format
                ingredients_str = custom_data['ingredients']
                if ingredients_str:
                    text += f"  Ingredientes:\n"
                    ingredients_list = [sanitize_text(ing.strip()) for ing in ingredients_str.split(',')]
                    for ing in ingredients_list:
                        text += f"    - {ing}\n"
    
    text += "-" * line_width + "\n"
    
    # Totals
    total_str = f"${total:.2f}"
    text += f"{'TOTAL:':<20}{total_str:>{line_width - 20}}\n"
    text += "\n"
    
    # Payment methods
    text += "PAGOS:\n"
    
    # Check if this is a credit sale
    if hasattr(venta, 'cuenta_por_cobrar') and venta.cuenta_por_cobrar:
        # This is a credit sale
        text += f"{'Crédito':<20}{total_str:>{line_width - 20}}\n"
    else:
        # Regular sale with payment methods
        for metodo_pago in venta.metodos_pago:
            metodo = metodo_pago.metodo
            monto = metodo_pago.monto
            monto_str = f"${monto:.2f}"
            text += f"{metodo:<20}{monto_str:>{line_width - 20}}\n"
    
    # Add payment specific comments if they exist
    if venta.comentario:
        text += f"Comentarios de Pago: {sanitize_text(venta.comentario)}\n"
    
    text += "\n¡Gracias por su compra!\n\n\n"
    
    # Print to cash register printer
    return print_text(text, config['impresora_caja'])

def print_sale_documents(venta):
    """Print both kitchen order and receipt"""
    try:
        kitchen_success = print_kitchen_order(venta)
        receipt_success = print_receipt(venta)
        
        return {
            'kitchen_printed': kitchen_success,
            'receipt_printed': receipt_success,
            'success': kitchen_success and receipt_success
        }
    except Exception as e:
        print(f"Error printing sale documents: {e}")
        return {
            'kitchen_printed': False,
            'receipt_printed': False,
            'success': False,
            'error': str(e)
        }

if __name__ == "__main__":
    # Test function
    config = get_printer_config()
    print("Printer Configuration:")
    for key, value in config.items():
        print(f"  {key}: {value}")

def print_inventory_movement_ticket(movimiento):
    """Print inventory movement ticket on cash register printer"""
    try:
        config = get_printer_config()
        printer_name = config.get('impresora_caja', '')
        
        if not printer_name:
            return {'success': False, 'message': 'No hay impresora de caja configurada'}
        
        # Format ticket content using same logic as receipts (58mm thermal printer)
        line_width = 40
        
        # Build ticket text directly (like print_receipt function)
        text = f"MOVIMIENTO INVENTARIO\n"
        text += f"Movimiento #: {movimiento.id:06d}\n"
        text += f"Fecha: {movimiento.created_at.strftime('%d/%m/%Y %H:%M')}\n"
        text += "-" * line_width + "\n"
        
        # Company info
        empresa = sanitize_text(config.get('nombre_empresa', 'SUSHI CONTROL'))
        text += f"{empresa}\n"
        if config.get('telefono_empresa'):
            text += f"{sanitize_text(config.get('telefono_empresa', ''))}\n"
        if config.get('direccion_empresa'):
            text += f"{sanitize_text(config.get('direccion_empresa', ''))}\n"
        text += "-" * line_width + "\n"
        
        # Movement details
        tipo_desc = "ENTRADA" if movimiento.tipo == 'entrada' else "SALIDA"
        text += f"Tipo: {tipo_desc}\n"
        text += f"Usuario: {sanitize_text(movimiento.user.username)}\n"
        text += f"Insumo: {sanitize_text(movimiento.insumo.nombre)}\n"
        text += f"Cantidad: {movimiento.cantidad} {movimiento.insumo.unidad_medida}\n"
        text += "-" * line_width + "\n"
        
        # Stock information
        text += "STOCK:\n"
        text += f"  Anterior: {movimiento.stock_anterior} {movimiento.insumo.unidad_medida}\n"
        text += f"  Nuevo:    {movimiento.stock_nuevo} {movimiento.insumo.unidad_medida}\n"
        
        # Comment if exists (handle long text like in receipts)
        if movimiento.comentario:
            comentario = sanitize_text(movimiento.comentario)
            text += "-" * line_width + "\n"
            text += "COMENTARIO:\n"
            
            # Handle long comments by splitting at word boundaries
            if len(comentario) > line_width:
                words = comentario.split()
                current_line = ""
                for word in words:
                    if len(current_line + " " + word) <= line_width:
                        current_line += (" " + word) if current_line else word
                    else:
                        if current_line:
                            text += f"  {current_line}\n"
                        current_line = word
                if current_line:
                    text += f"  {current_line}\n"
            else:
                text += f"  {comentario}\n"
        
        # Footer
        text += "-" * line_width + "\n"
        text += f"Movimiento ID: #{movimiento.id}\n"
        text += "=" * line_width + "\n\n"
        
        # Print the ticket using the same function as receipts
        result = print_text(text, printer_name)
        
        return result
        
    except Exception as e:
        return {'success': False, 'message': f'Error al imprimir ticket: {str(e)}'}

def format_receipt_for_telegram(venta):
    """Formatea el recibo de venta para enviar por Telegram"""
    try:
        config = get_printer_config()
        
        # Header
        text = f"🧾 *RECIBO DE VENTA*\n"
        text += f"Venta #: `{venta.id:06d}`\n"
        text += f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n"
        
        # Company info
        empresa = sanitize_text(config.get('nombre_empresa', 'SUSHI CONTROL'))
        text += f"Empresa: *{empresa}*\n"
        text += "─" * 25 + "\n"
        
        # Cliente
        cliente_nombre = sanitize_text(venta.cliente.nombre if venta.cliente else 'Consumo Local')
        text += f"Cliente: {cliente_nombre}\n"
        
        # Comentarios generales
        if venta.comentario:
            text += f"Comentarios: {sanitize_text(venta.comentario)}\n"
        
        text += "─" * 25 + "\n"
        
        # Productos
        text += "*PRODUCTOS:*\n"
        for item in venta.items:
            name = sanitize_text(item.nombre)
            qty = item.cantidad
            unit_price = item.precio
            total_price = item.precio * item.cantidad
            
            text += f"• {name}\n"
            text += f"  Cant: {qty} x ${unit_price:.2f} = ${total_price:.2f}\n"
            
            # Recipe details for regular products
            if item.producto_id and item.producto and item.producto.recetas:
                text += f"  Receta:\n"
                for receta_item in item.producto.recetas:
                    insumo_nombre = sanitize_text(receta_item.insumo.nombre)
                    cantidad = receta_item.cantidad
                    unidad = sanitize_text(receta_item.insumo.unidad_medida)
                    text += f"    - {insumo_nombre}: {cantidad} {unidad}\n"
            
            # Custom roll details
            elif not item.producto_id and hasattr(item, 'custom_data') and item.custom_data:
                custom_data = item.custom_data if isinstance(item.custom_data, dict) else {}
                
                if custom_data.get('lotes'):
                    if custom_data.get('sameIngredients', False):
                        first_lote = custom_data['lotes'][0]
                        text += f"  Ingredientes para todas las {item.piezas} piezas:\n"
                        if first_lote.get('ingredientes'):
                            ingredients_list = [sanitize_text(ing.strip()) for ing in first_lote['ingredientes'].split(',')]
                            for ing in ingredients_list:
                                text += f"    - {ing}\n"
                    else:
                        text += f"  Lotes ({item.piezas} piezas):\n"
                        for lote in custom_data['lotes']:
                            text += f"  Lote {lote['numero']} ({lote['piezas']} piezas):\n"
                            if lote.get('ingredientes'):
                                ingredients_list = [sanitize_text(ing.strip()) for ing in lote['ingredientes'].split(',')]
                                for ing in ingredients_list:
                                    text += f"    - {ing}\n"
        
        text += "─" * 25 + "\n"
        
        # Totales (no taxes)
        total = venta.total
        
        text += f"*TOTAL: ${total:.2f}*\n"
        
        # Payment methods
        text += "─" * 25 + "\n"
        text += "*PAGOS:*\n"
        
        # Check if this is a credit sale
        if hasattr(venta, 'cuenta_por_cobrar') and venta.cuenta_por_cobrar:
            # This is a credit sale
            text += f"💳 Crédito: ${total:.2f}\n"
        else:
            # Regular sale with payment methods
            for metodo_pago in venta.metodos_pago:
                metodo = metodo_pago.metodo
                monto = metodo_pago.monto
                text += f"💳 {metodo}: ${monto:.2f}\n"
        
        text += "─" * 25 + "\n"
        text += f"Gracias por su compra! 🙏"
        
        return text
        
    except Exception as e:
        return f"Error formateando recibo: {str(e)}"
