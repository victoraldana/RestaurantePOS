# telegram_utils.py
import requests
import json
from datetime import datetime
from typing import Dict, List, Optional
import database as db

class TelegramBot:
    """Clase para manejar el envío de reportes a Telegram"""
    
    def __init__(self):
        self.bot_token = None
        self.chat_id = None
        self.load_config()
    
    def load_config(self):
        """Carga la configuración del bot de Telegram desde la base de datos"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Obtener bot token
        cursor.execute("SELECT valor FROM configuracion WHERE clave = 'telegram_bot_token'")
        result = cursor.fetchone()
        self.bot_token = result[0] if result else None
        
        # Obtener chat ID
        cursor.execute("SELECT valor FROM configuracion WHERE clave = 'telegram_chat_id'")
        result = cursor.fetchone()
        self.chat_id = result[0] if result else None
        
        conn.close()
    
    def is_configured(self) -> bool:
        """Verifica si el bot está configurado"""
        return bool(self.bot_token and self.chat_id)
    
    def test_connection(self) -> tuple[bool, str]:
        """
        Prueba la conexión con el bot de Telegram
        Retorna: (success: bool, message: str)
        """
        if not self.is_configured():
            return False, "Bot no configurado. Configure el Token y Chat ID."
        
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/getMe"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    bot_name = data['result'].get('first_name', 'Bot')
                    return True, f"✅ Conexión exitosa con {bot_name}"
                else:
                    return False, f"❌ Error: {data.get('description', 'Error desconocido')}"
            else:
                return False, f"❌ Error HTTP {response.status_code}"
        
        except requests.exceptions.Timeout:
            return False, "❌ Timeout: El servidor no responde"
        except requests.exceptions.ConnectionError:
            return False, "❌ Error de conexión. Verifique su internet"
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    def send_message(self, message: str, parse_mode: str = "Markdown") -> tuple[bool, str]:
        """
        Envía un mensaje de texto a Telegram
        Args:
            message: El mensaje a enviar
            parse_mode: Formato del mensaje (Markdown o HTML)
        Returns:
            (success: bool, response_message: str)
        """
        if not self.is_configured():
            return False, "Bot no configurado"
        
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': parse_mode
            }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    return True, "Mensaje enviado exitosamente"
                else:
                    return False, f"Error: {data.get('description', 'Error desconocido')}"
            else:
                return False, f"Error HTTP {response.status_code}"
        
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def format_sales_report(self, ventas_data: List[Dict], stats: Dict[str, float]) -> str:
        """
        Formatea un reporte de ventas para Telegram
        Args:
            ventas_data: Lista de pedidos con sus detalles
            stats: Diccionario con totales (total, efectivo, debito, transferencia)
        Returns:
            Mensaje formateado en Markdown
        """
        # Encabezado
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
        mensaje = f"📊 *REPORTE DE VENTAS*\n"
        mensaje += f"🕒 {fecha_actual}\n"
        mensaje += "━━━━━━━━━━━━━━━━━━━━━\n\n"
        
        # Resumen financiero
        mensaje += "💰 *RESUMEN FINANCIERO*\n"
        mensaje += f"├ Total Ventas: *${stats.get('total', 0):,.0f}*\n"
        mensaje += f"├ Efectivo: ${stats.get('efectivo', 0):,.0f}\n"
        mensaje += f"├ Tarjeta Débito: ${stats.get('debito', 0):,.0f}\n"
        mensaje += f"├ Transferencia: ${stats.get('transferencia', 0):,.0f}\n"
        mensaje += f"└ Crédito: ${stats.get('credito', 0):,.0f}\n\n"
        
        # Detalles de pedidos
        if ventas_data:
            mensaje += f"📋 *PEDIDOS ({len(ventas_data)})*\n"
            mensaje += "━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            for idx, pedido in enumerate(ventas_data[:10], 1):  # Limitar a 10 pedidos para no exceder límite de Telegram
                mensaje += f"*Pedido #{idx}*\n"
                mensaje += f"🕐 {pedido.get('fecha', 'N/A')}\n"
                mensaje += f"👤 {pedido.get('cliente', 'Consumidor Final')}\n"
                mensaje += f"💳 {pedido.get('pago', 'N/A')}\n"
                mensaje += f"💵 Total: *${pedido.get('total', 0):,.0f}*\n"
                
                # Items del pedido
                items = pedido.get('items', [])
                if items:
                    mensaje += "📦 Items:\n"
                    for item in items:
                        mensaje += f"  • {item.get('name', 'N/A')} x{item.get('quantity', 0)} - ${item.get('subtotal', 0):,.0f}\n"
                
                mensaje += "\n"
            
            if len(ventas_data) > 10:
                mensaje += f"_... y {len(ventas_data) - 10} pedidos más_\n\n"
        else:
            mensaje += "📋 No hay ventas en el período seleccionado\n\n"
        
        mensaje += "━━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += "_Generado automáticamente por TurinSystem POS_"
        
        return mensaje
    
    def format_products_used_report(self, productos_usados: List[Dict]) -> str:
        """
        Formatea un reporte de productos usados para Telegram
        Args:
            productos_usados: Lista de diccionarios con ingrediente, cantidad, unidad
        Returns:
            Mensaje formateado en Markdown
        """
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
        mensaje = f"📦 *REPORTE DE PRODUCTOS USADOS*\n"
        mensaje += f"🕒 {fecha_actual}\n"
        mensaje += "━━━━━━━━━━━━━━━━━━━━━\n\n"
        
        if productos_usados:
            mensaje += f"*Total de ingredientes: {len(productos_usados)}*\n\n"
            
            for item in productos_usados:
                ingrediente = item.get('ingrediente', 'N/A')
                cantidad = item.get('cantidad', 0)
                unidad = item.get('unidad', '')
                
                mensaje += f"• *{ingrediente}*: {cantidad:g} {unidad}\n"
        else:
            mensaje += "📦 No hay productos usados en el período seleccionado\n"
        
        mensaje += "\n━━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += "_Generado automáticamente por TurinSystem POS_"
        
        return mensaje
    
    def format_inventory_report(self, inventario: List[Dict]) -> str:
        """
        Formatea un reporte de inventario actual para Telegram
        Args:
            inventario: Lista de diccionarios con ingrediente, stock, unidad
        Returns:
            Mensaje formateado en Markdown
        """
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
        mensaje = f"📋 *REPORTE DE INVENTARIO ACTUAL*\n"
        mensaje += f"🕒 {fecha_actual}\n"
        mensaje += "━━━━━━━━━━━━━━━━━━━━━\n\n"
        
        if inventario:
            # Separar por stock bajo y stock normal
            stock_bajo = []
            stock_normal = []
            
            for item in inventario:
                stock = float(item.get('stock', 0))
                if stock < 50:  # Umbral de stock bajo
                    stock_bajo.append(item)
                else:
                    stock_normal.append(item)
            
            # Alertas de stock bajo
            if stock_bajo:
                mensaje += "⚠️ *ALERTAS - STOCK BAJO*\n"
                for item in stock_bajo:
                    ingrediente = item.get('ingrediente', 'N/A')
                    stock = item.get('stock', 0)
                    unidad = item.get('unidad', '')
                    mensaje += f"🔴 *{ingrediente}*: {stock:g} {unidad}\n"
                mensaje += "\n"
            
            # Inventario normal
            if stock_normal:
                mensaje += "✅ *INVENTARIO NORMAL*\n"
                for item in stock_normal[:20]:  # Limitar a 20 items
                    ingrediente = item.get('ingrediente', 'N/A')
                    stock = item.get('stock', 0)
                    unidad = item.get('unidad', '')
                    mensaje += f"• {ingrediente}: {stock:g} {unidad}\n"
                
                if len(stock_normal) > 20:
                    mensaje += f"\n_... y {len(stock_normal) - 20} productos más_\n"
        else:
            mensaje += "📦 El inventario está vacío\n"
        
        mensaje += "\n━━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += "_Generado automáticamente por TurinSystem POS_"
        
        return mensaje
    
    def send_sales_report(self, ventas_data: List[Dict], stats: Dict[str, float]) -> tuple[bool, str]:
        """Envía un reporte de ventas a Telegram"""
        message = self.format_sales_report(ventas_data, stats)
        return self.send_message(message)
    
    def send_products_used_report(self, productos_usados: List[Dict]) -> tuple[bool, str]:
        """Envía un reporte de productos usados a Telegram"""
        message = self.format_products_used_report(productos_usados)
        return self.send_message(message)
    
    def send_inventory_report(self, inventario: List[Dict]) -> tuple[bool, str]:
        """Envía un reporte de inventario a Telegram"""
        message = self.format_inventory_report(inventario)
        return self.send_message(message)
    
    def format_gasto_report(self, gasto_data: Dict) -> str:
        """
        Formatea un reporte de gasto individual para Telegram
        Args:
            gasto_data: Diccionario con monto, categoria, comentario, usuario, fecha
        Returns:
            Mensaje formateado en Markdown
        """
        fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M")
        mensaje = f"💸 *NUEVO GASTO REGISTRADO*\n"
        mensaje += f"🕒 {fecha_actual}\n"
        mensaje += "━━━━━━━━━━━━━━━━━━━━━\n\n"
        
        # Detalles del gasto
        mensaje += f"💵 *Monto:* ${gasto_data.get('monto', 0):,.0f}\n"
        
        if gasto_data.get('categoria'):
            mensaje += f"📂 *Categoría:* {gasto_data.get('categoria')}\n"
        
        mensaje += f"📝 *Descripción:*\n{gasto_data.get('comentario', 'Sin descripción')}\n\n"
        
        if gasto_data.get('usuario'):
            mensaje += f"👤 *Registrado por:* {gasto_data.get('usuario')}\n"
        
        mensaje += "\n━━━━━━━━━━━━━━━━━━━━━\n"
        mensaje += "_Generado automáticamente por TurinSystem POS_"
        
        return mensaje
    
    def send_gasto_report(self, gasto_data: Dict) -> tuple[bool, str]:
        """Envía un reporte de gasto individual a Telegram"""
        message = self.format_gasto_report(gasto_data)
        return self.send_message(message)


# Función helper para obtener una instancia del bot
def get_telegram_bot() -> TelegramBot:
    """Retorna una instancia configurada del bot de Telegram"""
    return TelegramBot()


# Función helper para guardar la configuración
def save_telegram_config(bot_token: str, chat_id: str) -> bool:
    """
    Guarda la configuración del bot de Telegram
    Args:
        bot_token: Token del bot de Telegram
        chat_id: ID del chat o canal donde enviar mensajes
    Returns:
        True si se guardó exitosamente
    """
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Insertar o actualizar bot token
        cursor.execute("""
            INSERT INTO configuracion (clave, valor) 
            VALUES ('telegram_bot_token', ?)
            ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor
        """, (bot_token,))
        
        # Insertar o actualizar chat ID
        cursor.execute("""
            INSERT INTO configuracion (clave, valor) 
            VALUES ('telegram_chat_id', ?)
            ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor
        """, (chat_id,))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error guardando configuración de Telegram: {e}")
        return False

