import socket

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cliente:
    cliente.sendto(b"Hola UDP", ("127.0.0.1", 5001))
    datos, direccion = cliente.recvfrom(1024)
    print(datos.decode())