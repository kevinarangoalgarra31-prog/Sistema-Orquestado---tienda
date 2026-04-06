from xmlrpc.server import SimpleXMLRPCServer
import xmlrpc.client
import json


class ServidorInventario:
    def __init__(self):
        self.inventario_ip = "127.0.0.1"
        self.port = 10002
        
    def iniciar_componente(self):
        server = SimpleXMLRPCServer((self.inventario_ip, self.port), allow_none=True)
        server.register_instance(ComponenteInventario())
        print("Servidor corriendo en", self.inventario_ip, "puerto", self.port)
        print("Esperando conexiones...\n")
        server.serve_forever()

        
    
class ComponenteInventario:
    def __init__(self):
        
        # Conexiones 
        self.middleware_ip = "127.0.0.1"
        self.middleware_port = 10000
        self.conexion_middleware = xmlrpc.client.ServerProxy(
            f"http://{self.middleware_ip}:{self.middleware_port}", allow_none=True
        )
        
        self.inventario = {
            "1": {"nombre": "Monitor", "stock": 100, "precio": 250},
            "2": {"nombre": "Teclado", "stock": 200, "precio": 50},
            "3": {"nombre": "Mouse", "stock": 300, "precio": 25},
            "4": {"nombre": "Dulce", "stock": 400, "precio": 10},
            "5": {"nombre": "Chocorramo", "stock": 10, "precio": 500}
        }
        
    def formatoSolicitud(self, tipoSolicitud, datosJson, estado):
        request = {
            "tipo": tipoSolicitud,
            "datosJson": datosJson,
            "estado": estado
        }
        return json.dumps(request, indent=4, ensure_ascii=False)
                
    # Funciones principales del componente
    def obtener_inventario (self):
        print("Enviando inventario...")
        return json.dumps(self.inventario, indent=4, ensure_ascii=False)
    
    def cargar_productos(self, datos):
        datos_dict = json.loads(datos)
        
        for producto in datos_dict["datosJson"]["productos"]:
            id = str(producto["id"])
            nombre = producto["producto"]
            cantidad = producto["cantidad"]
            precio = producto["precio"]

            if id in self.inventario:
                # Sumar al stock existente
                self.inventario[id]["stock"] += cantidad
                # Actualizar nombre y precio por si cambian
                self.inventario[id]["nombre"] = nombre
                self.inventario[id]["precio"] = precio
            else:
                # Nuevo producto
                self.inventario[id] = {
                    "nombre": nombre,
                    "stock": cantidad,
                    "precio": precio
                }

        return f"Inventario actualizado correctamente. Total productos: {len(self.inventario)}"

            
    def actualizar_inventario(self, datos):
        try:
            datos_dict = json.loads(datos)
            tipo_solicitud = datos_dict.get("tipoSolicitud")
            productos = datos_dict.get("datosJson", {}).get("productos", [])

            if tipo_solicitud not in ("descuento", "aumento"):
                return "Tipo de solicitud no reconocido. Debe ser 'descuento' o 'aumento'."

            for producto in productos:
                id = str(producto.get("id"))
                cantidad = producto.get("cantidad", 0)

                if id not in self.inventario:
                    print(f"[ADVERTENCIA] Producto con id {id} no encontrado en inventario.")
                    continue  # se salta ese producto sin romper el flujo

                # Actualización del stock
                if tipo_solicitud == "descuento":
                    nuevo_stock = self.inventario[id]["stock"] - cantidad
                    self.inventario[id]["stock"] = max(nuevo_stock, 0)  # evita negativos
                    
                elif tipo_solicitud == "aumento":
                    self.inventario[id]["stock"] += cantidad

            print(f"Inventario actualizado por solicitud '{tipo_solicitud}'.")
            envio_contabilidad = self.formatoSolicitud("contabilidad", datos_dict["datosJson"], "factura aprobada")
            print("Enviando datos para contabilidad al middleware...")
            return envio_contabilidad

        except json.JSONDecodeError:
            return "Error: los datos recibidos no son un JSON válido."
        except Exception as e:
            return f"Error inesperado al actualizar inventario: {e}"

    def cargar_requerimientos_productos(self):
        mensajes = []

        UMBRAL_BAJO = 50
        productos_bajo_stock = []

        # Mensaje inicial con inventario como diccionario
        mensajes.append({"Estado del inventario": self.inventario})
        mensajes.append("Requerimientos de reposición:")

        # Construimos mensajes legibles por producto
        for id_producto, info in self.inventario.items():
            nombre = info["nombre"]
            stock = info["stock"]
            necesita_reponer = stock < UMBRAL_BAJO

            mensajes.append(f"{nombre} - stock actual: {stock} - necesita reponer: {necesita_reponer}")

            if necesita_reponer:
                productos_bajo_stock.append(f"{nombre} (stock: {stock})")

        # Mensaje de alerta para productos con stock bajo
        if productos_bajo_stock:
            mensajes.append("Productos con stock muy bajo:")
            for p in productos_bajo_stock:
                mensajes.append(f"- {p}")
        else:
            mensajes.append("Todos los productos tienen stock suficiente.")

        # Imprimir localmente en middleware
        for m in mensajes:
            print(m)

        # Retornar un JSON válido con solo los mensajes
        envio_proveedores = json.dumps({
            "tipo": "requerimientos",
            "mensajes": mensajes,
            "estado": "enviado desde inventario"
        }, ensure_ascii=False, indent=4)

        return envio_proveedores


if __name__ == "__main__":
    
    servidor = ServidorInventario()
    servidor.iniciar_componente()