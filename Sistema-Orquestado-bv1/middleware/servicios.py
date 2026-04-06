import json
from xmlrpc.client import ServerProxy
from conexiones_rpc import ConexionesRPC

class ServiciosMiddleware:
    def __init__(self):
        self.conexiones = ConexionesRPC()
        self.compras = ServerProxy(
            f"http://{self.conexiones.comprasIP}:{self.conexiones.comprasPort}", allow_none=True
        )
        self.contabilidad = ServerProxy(
            f"http://{self.conexiones.contabilidadIP}:{self.conexiones.contabilidadPort}", allow_none=True
        )
        self.inventario = ServerProxy(
            f"http://{self.conexiones.inventarioIP}:{self.conexiones.inventarioPort}", allow_none=True
        )

    # Servicios de compras-ventas
    def compras_envio(self, datos):
        return self.compras.registrar_compra(datos)

    def ventas_envio(self, datos):
        return self.compras.registrar_venta(datos)
    
    # Servicios de inventario
    def envio_inventario(self):
        return self.inventario.obtener_inventario() # Hecho

    def cargar_inventario(self, datos):
        return self.inventario.cargar_productos(datos)
    
    def actualizar_inventario(self, datos):
        return self.inventario.actualizar_inventario(datos)
    
    def cargar_requerimientos_productos(self):
        return self.inventario.cargar_requerimientos_productos()

    # Servicios de contabilidad
    def contabilidad_recibir_factura(self, datos):
        return self.contabilidad.recibir_factura(datos) # Falta
    
    def contabilidad_generar_factura(self, datos):
        return self.contabilidad.generar_factura(datos)
    
    def pasar_facturas(self):
        return self.contabilidad.obtener_facturas()
    
    
    # Funcion del formato de los mensajes
    def formatoSolicitud(self, tipoSolicitud, datosJson, estado):
        request = {
            "tipo": tipoSolicitud,
            "datosJson": datosJson,
            "estado": estado
        }
        return json.dumps(request)
