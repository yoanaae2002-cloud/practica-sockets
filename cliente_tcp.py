import socket

HOST = "127.0.0.1"
PUERTO = 5000

cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    cliente.connect((HOST, PUERTO))
    print("Conectado")
except ConnectionRefusedError:
    print("No hay servidor escuchando")

cliente.close()