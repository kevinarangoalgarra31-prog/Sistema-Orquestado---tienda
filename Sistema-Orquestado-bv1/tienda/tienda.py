# Carga, venta y transporte
import xmlrpc.client
import json

class Tienda:
    def __init__(self):
        self.middleware_ip = "127.0.0.1"
        self.middleware_port = "10000"
        self.name = "Tienda"
        self.conexion_middleware = xmlrpc.client.ServerProxy(
            f"http://{self.middleware_ip}:{self.middleware_port}", allow_none=True
        )
        
        # Conexion con transporte
        self.transporte_ip = "127.0.0.1"
        self.transporte_port = 10004
        # Conexión al RPC de Tienda
        self.conexion_transporte = xmlrpc.client.ServerProxy(
            f"http://{self.transporte_ip}:{self.transporte_port}", allow_none=True
        )
        
        self.historial_operaciones = []
        
    def formatoSolicitud(self, tipoSolicitud, datosJson):
        request = {
            "tipo": tipoSolicitud,
            "datosJson": datosJson,
            "estado": "pendiente"
        }
        return json.dumps(request)

    def entrada_datos_ventas(self):
        datos = {}
        datos["nombre"] = input("Ingrese el nombre del cliente: ")
        datos["documento"] = input("Ingrese el documento del cliente: ")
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
        elif tipo == "ventas":
            datos_envio = self.entrada_datos_ventas()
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

            # Si es una venta, ofrecer envío a transporte
            if tipo == "ventas":
                transporte_decision = input("¿Desea enviar esta venta a transporte? (s/n): ").strip().lower()
                if transporte_decision == "s":
                    print("\nServicio de transporte...\n")
                    direccion = str(input("Ingrese su dirección de entrega: "))
                    transporte = self.conexion_transporte.transporte(respuesta, direccion)
                    print(f"Respuesta del servicio de transporte: {transporte}")
        except Exception as e:
            print(f"\nError al enviar datos al middleware: {e}")

    def carga_productos_solicitud(self):
        print("Muestra del inventario actual:")
        try:
            productos_disponibles = self.conexion_middleware.orquestar_productos()
            print(productos_disponibles)
        except Exception as e:
            print(f"No se pudo obtener el inventario: {e}")

        productos = []
        tipo = "cargar productos"

        while True:
            idx = input("Ingrese el id del producto (o presione Enter para terminar): ")
            if idx == "":
                break
            nombre_producto = input("Ingrese el nombre del producto: ")
            try:
                cantidad = int(input("Ingrese la cantidad del producto: "))
                precio = float(input("Ingrese el precio del producto: "))
            except ValueError:
                print("Por favor, ingrese un valor numérico válido.")
                continue
            productos.append({
                "id": int(idx),
                "producto": nombre_producto,
                "cantidad": int(cantidad),
                "precio": float(precio)
            })

        datos = {"productos": productos}
        solicitud = self.formatoSolicitud(tipo, datos)
        print("Enviando solicitud de carga de productos al middleware...")

        try:
            request = self.conexion_middleware.orquestar(solicitud)
            print("\nRespuesta recibida del middleware:")
            print(request)
        except Exception as e:
            print(f"\nError al enviar datos al middleware: {e}")


    def pedir_facturas_contabilidad(self):
        try:
            facturas = self.conexion_middleware.orquestar_facturas()
            print(facturas)
        except Exception as e:
            print(f"Error al solicitar facturas: {e}")


if __name__ == "__main__":
    tienda = Tienda()
    print("Bienvenido al sistema de orquestación.")

    while True:
        print("\nOpciones disponibles:")
        print("1. Enviar datos al middleware y mostrar productos disponibles")
        print("2. Cargar productos al inventario")
        print("3. Solicitar facturas de contabilidad")
        print("4. Salir")

        opcion = input("Seleccione una opción (1/2/3/4): ")

        if opcion == "1":
            tienda.envio_datos_middleware(None)
        elif opcion == "2":
            tienda.carga_productos_solicitud()
        elif opcion == "3":
            tienda.pedir_facturas_contabilidad()
        elif opcion == "4":
            break
        else:
            print("Opción no válida. Por favor, seleccione una opción válida.")

    print("\nGracias por utilizar el sistema de orquestación.")