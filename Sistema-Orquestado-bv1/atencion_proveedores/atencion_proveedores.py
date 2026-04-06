# Registrar compra y carga de requerimientos 

import xmlrpc.client
import json

class AtencionProveedores:
    def __init__(self):
        self.middleware_ip = "127.0.0.1"
        self.middleware_port = 10000
        self.conexion_middleware = xmlrpc.client.ServerProxy(
            f"http://{self.middleware_ip}:{self.middleware_port}", allow_none=True
        )
        self.historial_operaciones = []
    
    def formatoSolicitud(self, tipoSolicitud, datosJson):
        request = {
            "tipo": tipoSolicitud,
            "datosJson": datosJson,
            "estado": "pendiente"
        }
        return json.dumps(request)

    def entrada_datos_compras(self):
        datos = {}
        datos["id_factura"] = input("Ingrese el id de la factura: ")
        datos["proveedor"] = input("Ingrese el proveedor: ")
        datos["fecha"] = input("Ingrese la fecha de la compra (YYYY-MM-DD): ")
        datos["productos"] = []

        while True:
            id_str = input("Ingrese el id del producto (o presione Enter para terminar): ")
            if id_str == "":
                break
            try:
                id = int(id_str)
                producto = input("Ingrese el nombre del producto: ")
                cantidad = int(input("Ingrese la cantidad del producto: "))
                precio = float(input("Ingrese el precio del producto: "))

                datos["productos"].append({
                    "id": id,
                    "producto": producto,
                    "cantidad": cantidad,
                    "precio": precio
                })
            except ValueError:
                print("Por favor, ingrese un valor numérico válido.")

        return datos


    def envio_datos_middleware(self, tipo):
        tipo = input("Ingrese el tipo de solicitud: ").strip()

        if tipo == "productos":
            datos_envio = {}
            print("Se mostrará la lista de productos disponibles.")
        elif tipo == "compras":
            datos_envio = self.entrada_datos_compras()
        else:
            print("Tipo de solicitud no válido.")
            return

        self.historial_operaciones.append({"tipo": tipo, "datos": datos_envio})
        solicitud = self.formatoSolicitud(tipo, datos_envio)

        print(f"\nEnviando solicitud de tipo '{tipo}' al middleware...")

        try:
            respuesta = self.conexion_middleware.orquestar(solicitud)
            print("\nRespuesta recibida del middleware:")
            print(respuesta)

        except Exception as e:
            print(f"\nError al enviar datos al middleware: {e}")

    def solicitar_requerimientos(self):
        try:
            requerimientos = self.conexion_middleware.orquestar_cargar_requerimientos()
            print(requerimientos)
        except Exception as e:
            print(f"Error al solicitar requerimientos: {e}")


if __name__ == "__main__":
    atencion = AtencionProveedores()
    print("Bienvenido al sistema de orquestación.")

    while True:
        print("\nOpciones disponibles:")
        print("1. Enviar datos al middleware y mostrar productos disponibles")
        print("2. Solicitar requerimientos de contabilidad")
        print("3. Salir")

        opcion = input("Seleccione una opcion (1/2/3): ")

        if opcion == "1":
            atencion.envio_datos_middleware(None)
        elif opcion == "2":
            atencion.solicitar_requerimientos()
        elif opcion == "3":
            break
        else:
            print("Opción no válida. Por favor, seleccione una opción válida.")

    print("\nGracias por utilizar el sistema de orquestación.")