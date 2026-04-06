from xmlrpc.server import SimpleXMLRPCServer
import json
import socket
from conexiones_rpc import ConexionesRPC
from servicios import ServiciosMiddleware

HOSTIP = "127.0.0.1"
PORT = 10000

class ComponenteMiddleware:
    
    def __init__(self):
        self.name = "Middleware"
        self.servidorIP = HOSTIP
        self.serverPort = PORT
        
    def iniciarServicio(self):
        print(f"Servidor RPC Middleware escuchando en {self.servidorIP}:{self.serverPort}...")
        server = SimpleXMLRPCServer((self.servidorIP, self.serverPort), allow_none=True)
        server.register_instance(EstructuraOrquestador())
        print("Esperando solicitudes...\n")
        server.serve_forever()


class EstructuraOrquestador:
    
    def __init__(self):
        self.conexiones = ConexionesRPC()
        self.compras = self.conexiones.comprasRPC
        self.inventario = self.conexiones.inventarioRPC
        self.contabilidad = self.conexiones.contabilidadRPC
        self.servicios = ServiciosMiddleware()

    def orquestar(self, datosJson):
        print("Iniciando orquestación general...")

        try:
            datos_json = datosJson
            datos = json.loads(datosJson)
            tipo = datos.get("tipo")

            if tipo == "compras":
                return self.orquestar_compra(datos_json)
            elif tipo == "ventas":
                return self.orquestar_venta(datos_json)
            elif tipo == "cargar productos":
                return self.orquestar_cargar_productos(datos_json)
            elif tipo == "productos":
                return self.orquestar_productos()
            else:
                return {"error": f"Tipo de operación desconocido: {tipo}"}

        except Exception as e:
            return {"error": f"Error en la orquestación: {str(e)}"}

    def orquestar_compra(self, datos):
        print("Iniciando orquestación de compra...")
        try:
            envio_compra = self.servicios.compras_envio(datos)
            envio_inventario = self.servicios.actualizar_inventario(envio_compra)
            envio_contabilidad = self.servicios.contabilidad_recibir_factura(envio_inventario)
            print("Respuesta desde servicios:", envio_inventario)
            return envio_inventario
            
        except Exception as e:
            return {"error": f"Fallo al orquestar compra: {str(e)}"}

    def orquestar_venta(self, datos):
        print("Iniciando orquestación de venta...")
        try:
            envio_ventas = self.servicios.ventas_envio(datos)
            envio_inventario = self.servicios.actualizar_inventario(envio_ventas)
            envio_contabilidad = self.servicios.contabilidad_generar_factura(envio_inventario)
            print("Respuesta final despues de la orquestacion:", envio_contabilidad)
            return envio_contabilidad
            
        except Exception as e:
            return {"error": f"Fallo al orquestar venta: {str(e)}"}

    # Funciones de Inventario   
    def orquestar_productos(self):
        print("Obteniendo productos disponibles de inventario...")
        return self.servicios.envio_inventario() # Hecho
    
    def orquestar_cargar_productos(self, datos):
        print("Iniciando orquestación de inventario...")
        try:
            envio_inventario = self.servicios.cargar_inventario(datos)
            print("Respuesta desde servicios:")
            return {"estado": "ok", "mensaje": "Productos cargados correctamente", "respuesta": envio_inventario}
            
        except Exception as e:
            return {"error": f"Fallo al orquestar productos: {str(e)}"}
        

    def orquestar_cargar_requerimientos(self):
        print("Iniciando orquestación de contabilidad...")
        return self.servicios.cargar_requerimientos_productos()
    
    def orquestar_facturas(self):
        print("Iniciando orquestación de contabilidad...")
        return self.servicios.pasar_facturas()


if __name__ == "__main__":
    try:
        middleware = ComponenteMiddleware()
        middleware.iniciarServicio()
    except KeyboardInterrupt:
        print("\nApagando middleware... Adiós mundo cruel.")
    except Exception as e:
        print(f"Error fatal en el middleware: {e}")
