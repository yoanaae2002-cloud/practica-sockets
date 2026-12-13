import socket

HOST = "127.0.0.1"
PORT = 5001

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as servidor:
    servidor.bind((HOST, PORT))
    print(f"UDP escuchando en {HOST}:{PORT}")
    datos, direccion = servidor.recvfrom(1024)
    print("Recibido de", direccion, datos.decode())
    servidor.sendto(b"OK UDP", direccion)