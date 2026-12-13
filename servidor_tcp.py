import socket
from datetime import datetime

HOST = "127.0.0.1"
PUERTO = 5000
SEGUNDOS_ESPERA = 30

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PUERTO))
    servidor.listen()
    print(f"Servidor escuchando en {HOST}:{PUERTO}")
    print("Esperando a un cliente...")

    conexion, direccion = servidor.accept()
    print("Cliente conectado:", direccion)
    conexion.settimeout(SEGUNDOS_ESPERA)

    while True:
        try:
            datos = conexion.recv(1024)
        except socket.timeout:
            print("Tiempo agotado")
            break
        if datos == b"":
            print("Cliente desconectado")
            break

        mensaje = datos.decode("utf-8").strip()
        print("Petición:", mensaje)

        partes = mensaje.split("|")
        comando = partes[0].upper()

        if comando == "HOLA" and len(partes) >= 2:
            respuesta = "OK|Hola " + partes[1]
        elif comando == "HOLA":
            respuesta = "ERROR|Falta el nombre"
        elif comando == "HORA":
            hora_actual = datetime.now().strftime("%H:%M:%S")
            respuesta = "OK|" + hora_actual
        elif comando == "SALIR":
            respuesta = "BYE"
        else:
            respuesta = "ERROR|Comando desconocido"

        print("Respuesta:", respuesta)
        conexion.sendall((respuesta + "\n").encode("utf-8"))

        if comando == "SALIR":
            break

    conexion.close()
    print("Conexión con el cliente cerrada")

print("Servidor cerrado")