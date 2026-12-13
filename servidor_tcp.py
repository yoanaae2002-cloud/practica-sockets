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
    conexion.settimeout(10)

    while True:
        try:
            datos = conexion.recv(1024)
        except socket.timeout:
            print(f"El cliente ha tardado demasiado")
            break
        if datos == b"":
            print("Cliente desconectado")
            break
        mensaje = datos.decode("utf-8")
        print("Recibido:", mensaje)
        conexion.sendall(("ECO: " + mensaje).encode("utf-8"))
        if mensaje.upper() == "SALIR":
            print("El cliente ha pedido SALIR")
            break

    conexion.close()
    print("Conexión con el cliente cerrada")

print("Servidor cerrado")