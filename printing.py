# printing.py
import sys
import subprocess
import datetime
import traceback
import textwrap

# Solo necesario en Windows
if sys.platform == "win32":
    try:
        import win32print
    except Exception:
        win32print = None


# ESC/POS Constants
ESC = "\x1b"
GS = "\x1d"

# Initialize
INIT = ESC + "@"

# Typography
BOLD_ON = ESC + "E" + "\x01"
BOLD_OFF = ESC + "E" + "\x00"

# Alignment
ALIGN_LEFT = ESC + "a" + "\x00"
ALIGN_CENTER = ESC + "a" + "\x01"
ALIGN_RIGHT = ESC + "a" + "\x02"


def send_to_printer(printer_name, content):
    print(f"Attempting to print to: {printer_name}")
    """
    Envía texto plano a la impresora indicada.
    - En Windows usa win32print (RAW).
    - En Linux/macOS usa lp (CUPS).
    Si falla, guarda el contenido en un archivo de fallback.
    """
    # Windows
    if sys.platform == "win32" and win32print is not None:
        try:
            hprinter = win32print.OpenPrinter(printer_name)
            try:
                job = win32print.StartDocPrinter(hprinter, 1, ("GourmetSys Ticket", None, "RAW"))
                win32print.StartPagePrinter(hprinter)
                try:
                    # Enviar bytes directamente (latin-1 para soportar acentos simples y bytes de control)
                    # Si utf-8 da problemas con los comandos ESC/POS en drivers RAW, usar latin-1 o cp850
                    win32print.WritePrinter(hprinter, content.encode("cp1252", errors="replace"))
                except Exception:
                    # Fallback a utf-8 si cp1252 falla (aunque cp1252 es más seguro para RAW bytes legacy)
                    win32print.WritePrinter(hprinter, content.encode("utf-8", errors="replace"))
                win32print.EndPagePrinter(hprinter)
                win32print.EndDocPrinter(hprinter)
                print(f"DEBUG: Impreso en '{printer_name}' (Windows).")
                return True
            finally:
                win32print.ClosePrinter(hprinter)
        except Exception as e:
            print("ERROR: no se pudo imprimir en Windows:", e)
            print("TRACE:", traceback.format_exc())

    # Linux / macOS
    else:
        try:
            lp_cmd = ["lp", "-d", printer_name, "-o", "raw"] # -o raw es importante para ESC/POS
            p = subprocess.Popen(lp_cmd, stdin=subprocess.PIPE)
            p.communicate(input=content.encode("utf-8"))
            if p.returncode == 0:
                print(f"DEBUG: Enviado a '{printer_name}' via lp.")
                return True
            else:
                print(f"ERROR: lp devolvió código {p.returncode}.")
        except Exception as e:
            print("ERROR: no se pudo imprimir en Linux/macOS:", e)
            print("TRACE:", traceback.format_exc())

    # Fallback -> guardar en archivo
    try:
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"printer_fallback_{ts}.txt"
        with open(filename, "wb") as f:
            # En fallback guardamos bytes para poder inspeccionar los códigos de control
            f.write(content.encode("cp1252", errors="replace"))
        print(f"WARNING: No se pudo imprimir, guardado en '{filename}'.")
    except Exception as e:
        print("ERROR: tampoco se pudo guardar fallback:", e)

    return False


def print_receipt(sale_details, config):
    try:
        printer_name = config.get("cash_register_printer", "default_cash_register_printer")
        # Ancho 32 para papel de 58mm/48mm
        LINE_WIDTH = 32
        
        # Importar función de sanitización
        from print_utils import sanitize_text

        order_id = sale_details.get('id_venta', 'N/A')
        current_time = datetime.datetime.now().strftime('%d/%m/%Y %H:%M')
        
        # Iniciar buffer de impresión
        content = INIT
        
        # HEADER
        content += ALIGN_CENTER
        content += BOLD_ON + "RECIBO DE VENTA" + BOLD_OFF + "\n"
        content += f"Venta #: {order_id}\n"
        content += f"{current_time}\n"
        content += ALIGN_LEFT
        content += "-" * LINE_WIDTH + "\n"
        
        # CLIENTE
        cliente = sanitize_text(sale_details.get('cliente', 'Consumidor Final'))
        content += f"Cliente: {cliente}\n"
        
        # COMENTARIOS GENERALES
        if sale_details.get('comentarios'):
            content += f"Nota: {sanitize_text(sale_details.get('comentarios'))}\n"
        
        content += "-" * LINE_WIDTH + "\n"

        # PRODUCTOS
        # Formato compacto:
        # (Cant)   Producto      Total
        content += BOLD_ON + "{:<3} {:<20} {:>7}".format("Cant", "Producto", "Total") + BOLD_OFF + "\n"
        content += "-" * LINE_WIDTH + "\n"

        for item in sale_details.get('detalle', []):
            name = sanitize_text(item.get('nombre', 'N/A'))
            qty = item.get('cantidad', 0)
            unit_price = item.get('precio_unitario', 0)
            total_price = item.get('total', 0)

            # Nombre del producto (puede ser largo), lo ponemos en su propia línea si es necesario
            # o usamos wrap si queremos ahorrar espacio vertical, pero una línea limpia es mejor.
            # Vamos a intentar poner Cant - Nombre - Total en una línea si cabe, si no, wrap.
            
            # Estrategia: Nombre arriba, detalles abajo suele ser más legible en tickets estrechos
            content += BOLD_ON + f"{name}" + BOLD_OFF + "\n"
            content += f" {qty} x ${unit_price:,.0f}           ${total_price:,.0f}\n" 
            
            # DETALLES PERSONALIZADOS (Ingredientes)
            if item.get('custom_data'):
                custom_data = item['custom_data']
                if custom_data.get('lotes'):
                    if custom_data.get('sameIngredients', False):
                        first_lote = custom_data['lotes'][0]
                        if first_lote.get('ingredientes'):
                            content += "  (Ingredientes)\n"
                            ingredients_list = [sanitize_text(ing.strip()) for ing in first_lote['ingredientes'].split(',')]
                            # Juntar en líneas para ahorrar espacio
                            current_line = "  "
                            for ing in ingredients_list:
                                if len(current_line) + len(ing) + 2 > LINE_WIDTH:
                                    content += current_line + "\n"
                                    current_line = "  " + ing + ", "
                                else:
                                    current_line += ing + ", "
                            if current_line.strip() != "":
                                content += current_line.rstrip(", ") + "\n"
                    else:
                        content += "  (Personalizado por grupo)\n"
                        for lote in custom_data['lotes']:
                            if lote.get('ingredientes'):
                                content += f"  G{lote['numero']}: {lote.get('ingredientes')[:20]}...\n"
                
                elif custom_data.get('ingredients'):
                    content += "  (Ingredientes)\n"
                    ingredients_list = [sanitize_text(ing.strip()) for ing in custom_data['ingredients'].split(',')]
                    current_line = "  "
                    for ing in ingredients_list:
                         content += f"  - {ing}\n"
            
            # DETALLES RECETA
            elif item.get('receta'):
                # Opcional mostrar receta en ticket de cliente? A veces ocupa mucho. Lo dejamos minimalista.
                pass

        content += "-" * LINE_WIDTH + "\n"
        
        # TOTALES
        total_val = sale_details.get('total', 0)
        total_str = f"${total_val:,.0f}"
        
        content += ALIGN_RIGHT
        content += BOLD_ON + f"TOTAL: {total_str}" + BOLD_OFF + "\n"
        content += ALIGN_LEFT
        content += "\n"

        # PAGOS
        content += BOLD_ON + "PAGOS:" + BOLD_OFF + "\n"
        pagos = sale_details.get('pagos', [])
        
        if not pagos:
            content += "No especificado\n"
        else:
            for pago in pagos:
                metodo = sanitize_text(pago.get('method', 'N/A'))
                monto = pago.get('amount', 0)
                monto_str = f"${monto:,.0f}"
                content += "{:<20} {:>10}\n".format(metodo[:20], monto_str)

        if sale_details.get('payment_comment'):
            content += f"Nota Pago: {sanitize_text(sale_details.get('payment_comment'))}\n"
        
        # PIE
        content += "\n"
        content += ALIGN_CENTER
        content += "¡Gracias por su compra!\n"
        content += "\n\n\n\n" # Feed final
        content += INIT # Reset al final por si acaso

        send_to_printer(printer_name, content)
        return True
        
    except Exception as e:
        print(f"Error generando recibo: {e}")
        traceback.print_exc()
        return False



def print_kitchen_order(sale_details, config):
    """
    Genera e imprime una comanda para la cocina con un formato limpio y legible.
    También ajusta nombres largos de productos.
    """
    try:
        printer_name = config.get("kitchen_printer", "default_kitchen_printer")
        # Ancho 32 para papel de 58mm/48mm
        LINE_WIDTH = 32
        
        # Importar función de sanitización
        from print_utils import sanitize_text

        # Iniciar buffer
        content = INIT
        
        # HEADER
        content += ALIGN_CENTER
        content += BOLD_ON + "COMANDA COCINA" + BOLD_OFF + "\n"
        
        order_id = sale_details.get('id_venta', 'N/A')
        current_time = datetime.datetime.now().strftime('%H:%M')
        content += f"#{order_id}   {current_time}\n"
        
        content += ALIGN_LEFT
        if sale_details.get('hora_retiro'):
             content += BOLD_ON + f"RETIRO: {sale_details.get('hora_retiro')}" + BOLD_OFF + "\n"
            
        content += f"Cli: {sanitize_text(sale_details.get('cliente', 'N/A'))}\n"
        content += "-" * LINE_WIDTH + "\n"

        # Detalle de productos (sin precios)
        for item in sale_details.get('detalle', []):
            qty = item.get('cantidad', 0)
            name = sanitize_text(item.get('nombre', 'Producto no especificado'))
            
            # Formato: (Qty) Nombre (en Negrita)
            content += BOLD_ON + f"({qty}) {name}" + BOLD_OFF + "\n"
            
            # Mostrar ingredientes si es un roll personalizado
            if item.get('custom_data'):
                custom_data = item['custom_data']
                if custom_data.get('lotes'):
                    if custom_data.get('sameIngredients', False):
                        first_lote = custom_data['lotes'][0]
                        if first_lote.get('ingredientes'):
                            ingredients_list = [sanitize_text(ing.strip()) for ing in first_lote['ingredientes'].split(',')]
                            content += "  Ingredientes:\n"
                            for ing in ingredients_list:
                                content += f"  - {ing}\n"
                    else:
                        for lote in custom_data['lotes']:
                            if lote.get('ingredientes'):
                                content += f"  G{lote['numero']}: {lote.get('ingredientes')}\n"
                elif custom_data.get('ingredients'):
                    content += "  Ingredientes:\n"
                    ingredients_list = [sanitize_text(ing.strip()) for ing in custom_data['ingredients'].split(',')]
                    for ing in ingredients_list:
                        content += f"  - {ing}\n"
            
            # Mostrar receta si es un producto regular
            elif item.get('receta'):
                content += "  Receta:\n"
                for ingrediente in item['receta']:
                    content += f"  - {sanitize_text(ingrediente['nombre'])}: {ingrediente['cantidad']}\n"
            
            content += "\n"  # Espacio entre ítems
        
        content += "-" * LINE_WIDTH + "\n"
         # Add general comments if they exist
        if sale_details.get('comentarios'):
            content += BOLD_ON + f"NOTA: {sanitize_text(sale_details.get('comentarios'))}" + BOLD_OFF + "\n"
        
        content += "\n\n\n" # Feed
        content += INIT

        send_to_printer(printer_name, content)
        return True

    except Exception as e:
        print(f"Error generando comanda: {e}")
        traceback.print_exc()
        return False




def print_report(report_title, headers, data, config):
    printer_name = config.get("report_printer", "default_report_printer")
    line_width = 32  # For 58mm paper

    content = f"\n--- REPORTE: {report_title[:line_width-10]} ---\n"
    content += f"Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
    content += "-" * line_width + "\n"

    # Calculate column widths dynamically
    num_columns = len(headers)
    if num_columns == 0:
        col_widths = []
    elif num_columns == 1:
        col_widths = [line_width]
    else:
        # Distribute width, giving a bit more to the first column (name/description)
        base_width = line_width // num_columns
        col_widths = [base_width] * num_columns
        # Add remaining width to the first column
        col_widths[0] += line_width - sum(col_widths)

    # Print headers
    formatted_headers = []
    for i, header in enumerate(headers):
        formatted_headers.append(header[:col_widths[i]].ljust(col_widths[i]))
    content += "".join(formatted_headers) + "\n"
    content += "-" * line_width + "\n"

    # Print data rows
    for row in data:
        formatted_row_lines = []
        wrapped_cols = []
        max_lines = 1

        # Wrap each column's content
        for i, item in enumerate(row):
            wrapped_item = textwrap.wrap(str(item), width=col_widths[i])
            wrapped_cols.append(wrapped_item)
            if len(wrapped_item) > max_lines:
                max_lines = len(wrapped_item)
        
        # Print each line of the wrapped content
        for line_idx in range(max_lines):
            current_line_parts = []
            for i, col_lines in enumerate(wrapped_cols):
                part = col_lines[line_idx] if line_idx < len(col_lines) else ""
                current_line_parts.append(part.ljust(col_widths[i]))
            content += "".join(current_line_parts) + "\n"

    content += "-" * line_width + "\n"
    content += f"--- FIN REPORTE: {report_title[:line_width-10]} ---\n\n\n"

    send_to_printer(printer_name, content)


def print_inventory(inventory_data, config):
    printer_name = config.get("inventory_printer", "default_inventory_printer")
    line_width = 32 # For 58mm paper

    content = "\n--- REPORTE DE INVENTARIO ---\n"
    content += f"Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
    content += "-" * line_width + "\n"
    content += "{:<18} {:>12}\n".format("Ingrediente", "Stock") # Adjusted widths
    content += "-" * line_width + "\n"
    for item in inventory_data:
        name = item['nombre']
        stock = f"{item['stock']:.2f}"
        
        # Wrap name if too long
        wrapped_name = textwrap.wrap(name, width=18)
        
        # First line with stock
        content += "{:<18} {:>12}\n".format(wrapped_name[0], stock)
        
        # Subsequent lines for long names
        for line in wrapped_name[1:]:
            content += "{:<18}\n".format(line)

    content += "-" * line_width + "\n"
    content += "--- FIN REPORTE DE INVENTARIO ---\n\n\n"

    send_to_printer(printer_name, content)
