import socket

HOST = "127.0.0.1"
PUERTO = 5000

mensaje = "Hola servidor, probando Yoana Álvarez Estévez"

cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    cliente.connect((HOST, PUERTO))
    print("Conectado")
    cliente.sendall(mensaje.encode("utf-8"))
    print("Mensaje enviado:", mensaje)
    respuesta = cliente.recv(1024)
    print("Respuesta del servidor:", respuesta.decode("utf-8"))
except ConnectionRefusedError:
    print("No hay servidor escuchando")

cliente.close()