import xmlrpc.client

class ConexionesRPC:
    def __init__(self):
        # IPs de los componentes
        self.comprasIP = "127.0.0.1"
        self.contabilidadIP = "127.0.0.1"
        self.inventarioIP = "127.0.0.1"

        # Puertos
        self.comprasPort = 10001
        self.inventarioPort = 10002
        self.contabilidadPort = 10003
        

        # Conexiones RPC
        self.comprasRPC = xmlrpc.client.ServerProxy(
            f"http://{self.comprasIP}:{self.comprasPort}", allow_none=True
        )
        self.contabilidadRPC = xmlrpc.client.ServerProxy(
            f"http://{self.contabilidadIP}:{self.contabilidadPort}", allow_none=True
        )
        self.inventarioRPC = xmlrpc.client.ServerProxy(
            f"http://{self.inventarioIP}:{self.inventarioPort}", allow_none=True
        )