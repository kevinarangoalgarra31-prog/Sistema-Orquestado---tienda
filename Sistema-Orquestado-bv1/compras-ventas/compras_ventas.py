from xmlrpc.server import SimpleXMLRPCServer
import xmlrpc.client
from dataclasses import dataclass
import json

@dataclass(frozen=True)
class Producto:
    id: int
    nombre: str
    cantidad: int
    precio: float

    @property
    def total(self):
        return self.cantidad * self.precio

@dataclass
class Venta:
    nombre_cliente: str
    documento: str
    fecha: str
    productos: list  # lista de Producto

    @property
    def total(self):
        return sum(p.total for p in self.productos)

@dataclass
class Compra:
    proveedor: str
    fecha: str
    productos: list  # lista de Producto

    @property
    def total(self):
        return sum(p.total for p in self.productos)

class ServidorComprasVentas:
    def __init__(self):
        self.host = "127.0.0.1"
        self.port = 10001
        self.middleware_host = "127.0.0.1"
        self.middleware_port = 10000
        self.conexion_middleware = xmlrpc.client.ServerProxy(
            f"http://{self.middleware_host}:{self.middleware_port}", allow_none=True
        )
        self.compras = []
        self.ventas = []

    def iniciar_servidor(self):
        server = SimpleXMLRPCServer((self.host, self.port), allow_none=True)
        server.register_instance(self)
        print(f"Servidor XML-RPC corriendo en: {self.host}:{self.port}")
        print("Esperando conexiones...\n")
        server.serve_forever()

    def generar_solicitud_middleware(self, tipo, datos, estado="pendiente"):
        envio = {
            "tipoSolicitud": tipo,   # 'inventario', 'contabilidad', etc
            "datosJson": datos,      # la info original de la venta/compra
            "estado": estado
        }
        return json.dumps(envio)

    def registrar_venta(self, request):
        datos_dict = json.loads(request)
        datos = datos_dict["datosJson"]
        productos = [Producto(p['id'], p['producto'], p['cantidad'], p['precio']) for p in datos["productos"]]
        venta = Venta(datos["nombre"], datos["documento"], datos["fecha"], productos)
        self.ventas.append(venta)
        print(f"Venta registrada para cliente {venta.nombre_cliente}, total: {venta.total}")

        solicitud_m = self.generar_solicitud_middleware("descuento", datos, estado="pendiente")
        return solicitud_m

    def registrar_compra(self, request):
        datos_dict = json.loads(request)
        datos = datos_dict["datosJson"]
        productos = [Producto(p['id'], p['producto'], p['cantidad'], p['precio']) for p in datos["productos"]]
        compra = Compra(datos["proveedor"], datos["fecha"], productos)
        self.compras.append(compra)
        print(f"Compra registrada de proveedor {compra.proveedor}, total: {compra.total}")

        solicitud_m = self.generar_solicitud_middleware("aumento", datos, estado="pendiente")
        return solicitud_m


if __name__ == "__main__":
    servidor = ServidorComprasVentas()
    servidor.iniciar_servidor()
