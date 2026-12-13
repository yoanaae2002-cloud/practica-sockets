import socket

HOST = "127.0.0.1"
PUERTO = 5000

cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    cliente.connect((HOST, PUERTO))
except ConnectionRefusedError:
    print("No hay servidor escuchando")
    cliente.close()
    exit()

print("Conectado")

cliente.sendall("HOLA\n".encode("utf-8"))
cliente.sendall("MSG|Buenos días\n".encode("utf-8"))
cliente.sendall("SALIR\n".encode("utf-8"))
print("He enviado 3 mensajes con 3 sendall()")

cliente.close()
print("Cliente cerrado")