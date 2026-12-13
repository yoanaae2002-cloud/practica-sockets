import socket

HOST = "127.0.0.1"
PUERTO = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PUERTO))
    servidor.listen()
    print(f"Servidor escuchando en {HOST}:{PUERTO}")
    print("Esperando a un cliente...")

    conexion, direccion = servidor.accept()
    print("Cliente conectado:", direccion)

    datos = conexion.recv(1024)
    print("Recibido:", datos.decode("utf-8"))

    conexion.sendall(b"ECO: " + datos)
    print("Respuesta enviada")

    conexion.close()
    print("Conexión con el cliente cerrada")

print("Servidor cerrado")