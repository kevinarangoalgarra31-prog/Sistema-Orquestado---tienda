import xmlrpc.client
import json
from xmlrpc.server import SimpleXMLRPCServer


class ServidorContabilidad:
    def __init__(self):
        self.contabilidad_ip = "127.0.0.1"
        self.contabilidad_port = 10003
        
    def iniciar_componente(self):
        server = SimpleXMLRPCServer((self.contabilidad_ip, self.contabilidad_port), allow_none=True)
        server.register_instance(ComponenteContabilidad())
        print("Servidor corriendo en", self.contabilidad_ip, "puerto", self.contabilidad_port)
        print("Esperando conexiones...\n")
        server.serve_forever()

class ComponenteContabilidad:
    def __init__(self):
        self.name = "Contabilidad"
        self.middleware_ip = "127.0.0.1"
        self.middleware_port = 10000
        self.conexion_middleware = xmlrpc.client.ServerProxy(
            f"http://{self.middleware_ip}:{self.middleware_port}", allow_none=True
        )
        
        # Guardar Facturas
        self.facturas = []
        
        
    def formato_json (self, tipo, datos, estado):
        request = {
            "tipo": tipo,
            "datosJson": datos,
            "estado": estado
        }
        return json.dumps(request, indent=4, ensure_ascii=False)
    
    def generar_factura(self, json_data):
        datos_dict = json.loads(json_data)
        
        # Obtenemos los productos y otros datos
        datos_producto = datos_dict.get("datosJson", {})
        productos = datos_producto.get("productos", [])
        
        # Revisamos si la factura está aprobada
        if datos_dict.get("estado") == "factura aprobada":
            # Calculamos el total
            total = sum(p["cantidad"] * p["precio"] for p in productos)
            
            factura = {
                "factura_id": "F-2025-00045",
                "nombre": datos_producto.get("nombre", "Desconocido"),
                "documento": datos_producto.get("documento", "N/A"),
                "fecha": datos_producto.get("fecha", "N/A"),
                "productos": productos,
                "total": total
            }
            self.facturas.append(factura)
            return json.dumps(factura, indent=4, ensure_ascii=False)
        
        else:
            # Caso de factura no aprobada
            mensaje = {"error": "Factura rechazada, no aprobada por inventario."}
            return json.dumps(mensaje, indent=4, ensure_ascii=False)

    
    def recibir_factura (self, json_data):
        datos_dict = json.loads(json_data)
        
        if datos_dict.get("estado") == "factura aprobada":
            self.facturas.append(datos_dict["datosJson"])
            return f"Factura recibida exitosamente de {datos_dict['datosJson']['proveedor']}."
        
        else:
            # Caso de factura no aprobada
            mensaje = {"error": "Factura rechazada, no aprobada por inventario."}
            return json.dumps(mensaje, indent=4, ensure_ascii=False)
    
    def obtener_facturas (self):
        return json.dumps(self.facturas, indent=4, ensure_ascii=False)
    
if __name__ == "__main__":
    componente = ServidorContabilidad()
    componente.iniciar_componente()