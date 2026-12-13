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

print("Conectado. Escribe mensajes (SALIR para terminar)")

while True:
 mensaje = input("> ")
 cliente.sendall(mensaje.encode("utf-8"))
 respuesta = cliente.recv(1024)
 print(respuesta.decode("utf-8"))
 if mensaje.upper() == "SALIR":
    break


cliente.close()
print("Cliente cerrado")