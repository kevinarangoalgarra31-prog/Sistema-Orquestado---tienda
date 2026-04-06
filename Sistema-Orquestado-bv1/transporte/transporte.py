import json
from xmlrpc.server import SimpleXMLRPCServer

class Transporte:
    def __init__(self):
        self.transporte_ip = "127.0.0.1"
        self.transporte_port = 10004
        self.factura = None

    def iniciar_servidor(self):
        with SimpleXMLRPCServer(
            (self.transporte_ip, self.transporte_port),
            allow_none=True,
            logRequests=False
        ) as server:
            server.register_instance(self)
            print(f"Servidor XML-RPC corriendo en: {self.transporte_ip}:{self.transporte_port}")
            print("Esperando conexión...\n")

            server.serve_forever()

    def transporte(self, factura, direccion):
        print("Factura recibida:")
        print(factura)
        print(f"Dirección de entrega: {direccion}")
        self.factura = factura
        
        if isinstance(factura, str):
            factura = json.loads(factura)

        envio = {
            "direccion": direccion,
            "factura": factura,
            "estado": "Solicitud de transporte recibida"
        }
        
        print(f"\nEnvio preparado:\n{envio}\n")

        return json.dumps(envio, indent=4, ensure_ascii=False)
    
if __name__ == "__main__":
    transporte = Transporte()
    transporte.iniciar_servidor()