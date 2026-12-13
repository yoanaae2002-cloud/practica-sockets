import socket
import time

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

    print("Espero 2 segundos para que lleguen todos los mensajes...")
    time.sleep(2)

    datos = conexion.recv(1024)
    print("Recibido en un solo recv():", datos)

    texto = datos.decode("utf-8")
    lista_mensajes = texto.split("\n")

    for mensaje in lista_mensajes:
        if mensaje != "":
            print("Mensaje separado:", mensaje)

    conexion.close()
    print("Conexión con el cliente cerrada")

print("Servidor cerrado")