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

print("Conectado. Comandos: HOLA|nombre, HORA, SALIR")

while True:
    mensaje = input("> ")
    if mensaje == "":
        continue
    cliente.sendall((mensaje + "\n").encode("utf-8"))
    respuesta = cliente.recv(1024).decode("utf-8").strip()
    print(respuesta)
    if respuesta == "BYE":
        break

cliente.close()
print("Cliente cerrado")