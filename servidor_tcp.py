import socket

HOST = "127.0.0.1"
PORT = 5000

servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind((HOST, PORT))
servidor.listen()
print(f"Servidor escuchando en {HOST}:{PORT}")

conexion, direccion = servidor.accept()
print("Cliente conectado:", direccion)

servidor.close()