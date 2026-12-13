# Práctica guiada UT03: primeros pasos con sockets

**Alumna:** Yoana Álvarez Estévez
**Módulo:** Programación de Servicios y Procesos (PSP)
**Unidad:** UT03 · Programación de comunicaciones en red
**Ciclo:** CFGS Desarrollo de Aplicaciones Multiplataforma · 2º DAM

---

## 1. Introducción

En esta práctica hice un cliente y un servidor con sockets en Python, primero con TCP y al final con UDP. La idea no era copiar un programa ya hecho, sino fijarme en qué pasa en cada paso y comprobarlo con el sistema operativo.

Trabajé en Windows, pero usé **WSL con Ubuntu**, porque la práctica usa comandos de Linux (`ss`, `lsof`, `nc`). Todo se probó en la misma máquina con `127.0.0.1` (loopback) y con dos terminales abiertas: una para el servidor (T1) y otra para el cliente o para las herramientas de prueba (T2). El navegador no lo usé como cliente porque habla HTTP y mi servidor todavía no.

El trabajo lo fui guardando en Git, con un commit al terminar cada fase en la rama `develop`.

Estructura de la carpeta:

```
practica-sockets/
├── servidor_tcp.py
├── cliente_tcp.py
├── servidor_udp.py
├── cliente_udp.py
└── README.md
```

---

## 2. Fase 1: servidor TCP en escucha

Lo primero fue crear el socket, hacerle `bind` a `127.0.0.1:5000` y ponerlo en `listen()`, sin aceptar clientes todavía.

```python
import socket

HOST = "127.0.0.1"
PORT = 5000

servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
servidor.bind((HOST, PORT))
servidor.listen()
print(f"Servidor escuchando en {HOST}:{PORT}")
input("Pulsa ENTER para cerrar el servidor...")
servidor.close()
```

| Elemento | Qué significa |
|---|---|
| `AF_INET` | Uso direcciones IPv4. |
| `SOCK_STREAM` | Socket orientado a conexión, o sea TCP. |
| `bind()` | Asocia el socket a una IP y un puerto locales. |
| `listen()` | Pone el socket en modo escucha. |

Con el servidor en marcha, desde la otra terminal comprobé el puerto con `ss` y con `lsof`:

```
$ ss -ltn | grep 5000
LISTEN 0      128         127.0.0.1:5000      0.0.0.0:*
$ lsof -i :5000
python3 2162 yoana 3u  IPv4 233935      0t0  TCP localhost:5000 (LISTEN)
```

El `LISTEN` en `127.0.0.1:5000` confirma que el puerto está en escucha, y `lsof` me dice que el dueño es el proceso `python3` con PID 2162. Al pulsar ENTER en el servidor y repetir `ss`, ya no salía nada.

**¿Qué diferencia hay entre que el programa imprima "Servidor escuchando" y comprobar con `ss` que el puerto está en LISTEN?**

El `print` solo es lo que el programa dice de sí mismo. `ss` le pregunta al sistema operativo (al kernel), que es el que de verdad tiene el puerto. Con `ss` compruebo que el estado es LISTEN y con `lsof` qué proceso lo tiene. Así no me fío solo del mensaje del programa.

---

## 3. Fase 2: `accept()`

Después cambié el `input()` por `accept()`:

```python
conexion, direccion = servidor.accept()
print("Cliente conectado:", direccion)
```

Al ejecutarlo, el servidor se quedó parado después del mensaje de escucha. Al principio parece que se ha colgado, pero no: `accept()` es **bloqueante** y está esperando a que llegue un cliente. Para probarlo, desde la otra terminal hice `nc 127.0.0.1 5000` y el servidor salió de la espera:

```
$ python3 servidor_tcp.py
Servidor escuchando en 127.0.0.1:5000
Cliente conectado: ('127.0.0.1', 35164)
```

- `5000` es el puerto del servidor.
- `35164` es un puerto efímero que el sistema le da al cliente. Cambia en cada conexión.

| Objeto | Qué es |
|---|---|
| `servidor` | Socket de escucha. Representa el servicio `127.0.0.1:5000`. |
| `conexion` | Socket nuevo para hablar con ese cliente concreto. |
| `direccion` | Tupla con la IP y el puerto del cliente. |

**¿Por qué `accept()` devuelve otro socket?**

Porque `servidor` tiene que seguir siendo el socket que escucha, el que está en la puerta esperando a más clientes. `conexion` es un canal exclusivo con el cliente que acaba de llegar. Si hablara por `servidor`, dejaría de poder escuchar.

---

## 4. Fase 3: cerrar bien con `with`

Una conexión no se puede quedar abierta sin control. Reescribí el servidor con `with`, que cierra el socket al salir del bloque aunque haya una excepción:

```python
import socket

HOST = "127.0.0.1"
PORT = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.bind((HOST, PORT))
    servidor.listen()
    print(f"Servidor escuchando en {HOST}:{PORT}")
    conexion, direccion = servidor.accept()
    with conexion:
        print("Cliente conectado:", direccion)
print("Servidor finalizado")
```

Se cierra primero `conexion` (el socket del cliente) y luego `servidor` (el de escucha). Para comprobarlo conecté con `nc`, vi que el servidor terminaba solo y volvía al prompt, y después `ss -ltn | grep 5000` ya no mostraba nada, así que el puerto quedó liberado.

```
$ python3 servidor_tcp.py
Servidor escuchando en 127.0.0.1:5000
Cliente conectado: ('127.0.0.1', 47418)
Servidor finalizado
$ ss -ltn | grep 5000
(sin salida: el puerto ya no está en LISTEN)
```
---

## 5. Fase 4: `Address already in use`

Durante el desarrollo voy a reiniciar el servidor muchas veces, así que tenía que saber diagnosticar este error. Para provocarlo, arranqué `servidor_tcp.py` en una terminal y, mientras estaba esperando, lo lancé otra vez en la segunda. El segundo falló:

```
Traceback (most recent call last):
  File "/home/yoana/practica-sockets/servidor_tcp.py", line 7, in <module>
    servidor.bind((HOST, PORT))
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^
OSError: [Errno 98] Address already in use
```

Lo que significa es que el puerto 5000 ya lo tiene otro proceso, y no puedo hacer `bind` dos veces a la misma dirección. Para diagnosticarlo usé `ss` y `lsof`:

```
LISTEN 0      128         127.0.0.1:5000      0.0.0.0:*    users:(("python3",pid=2614,fd=3))
COMMAND  PID  USER FD   TYPE DEVICE SIZE/OFF NODE NAME
python3 2614 yoana 3u  IPv4 252621      0t0  TCP localhost:5000 (LISTEN)
```

Con eso localicé el PID del proceso que ocupaba el puerto y lo cerré con `kill PID`. No usé `kill -9`, porque forzar la muerte del proceso es el último recurso: primero hay que intentar terminarlo de forma normal.

Después añadí `SO_REUSEADDR` antes de `bind()`:

```python
servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
servidor.bind((HOST, PORT))
```

**¿Para qué sirve `SO_REUSEADDR`?**

Le pide al sistema operativo que me deje reutilizar la dirección local cuando el puerto se ha cerrado hace poco (conexiones en `TIME_WAIT`). Eso viene muy bien en desarrollo, porque puedo reiniciar el servidor sin esperar. Pero no es magia: **no** me deja usar un puerto que otro servidor tiene activo en `LISTEN`. Lo comprobé lanzando dos servidores a la vez con la opción puesta, y el segundo siguió dando `Address already in use`.
---

## 9. Fase 5: cliente TCP

Hasta aquí `nc` era el cliente. Creé `cliente_tcp.py`, que se conecta con `connect()`:

```python
import socket

HOST = "127.0.0.1"
PORT = 5000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
    try:
        cliente.connect((HOST, PORT))
    except ConnectionRefusedError:
        print("No hay ningún servidor escuchando en ese puerto")
        raise SystemExit(1)
    print(f"Conectado a {HOST}:{PORT}")
```

Con el servidor arrancado, el cliente y el servidor muestran la conexión. Con el servidor apagado me salió `ConnectionRefusedError`, que significa que no hay nadie escuchando en ese puerto. Primero lo dejé sin controlar para leer el error y después lo capturé con el `try/except`.

Sin capturar el error:
```
  File "/home/yoana/practica-sockets/cliente_tcp.py", line 7, in <module>
    cliente.connect((HOST, PUERTO))
    ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^
ConnectionRefusedError: [Errno 111] Connection refused

```
Después de capturar el error con el `try/except`:
```
No hay servidor escuchando
````

---

## 10. Fases 6 y 7: bytes y servidor ECO

Un socket no manda `str` de Python, manda **bytes**. Por eso hay que convertir:

| Conversión | Código |
|---|---|
| `str` → `bytes` | `mensaje.encode("utf-8")` |
| `bytes` → `str` | `datos.decode("utf-8")` |

Probé con "Hola" y luego con `Mañana, canción, ñandú`. En el servidor, `datos` mostraba los bytes (por ejemplo `\xc3\xb1` para la `ñ`). Así vi por qué UTF-8 importa: **un carácter no siempre es un byte**. La `ñ` y las tildes ocupan dos bytes.

El servidor ECO devuelve lo que recibe con el prefijo `ECO: `:

```python
# servidor
datos = conexion.recv(1024)
conexion.sendall(b"ECO: " + datos)

# cliente
cliente.sendall(b"Hola")
respuesta = cliente.recv(1024)
print(respuesta.decode("utf-8"))
```

El cliente manda `Hola` y recibe `ECO: Hola`. Usé `sendall()` y no `send()` porque `sendall()` intenta enviar todos los bytes.

Servidor:
```
Servidor escuchando en 127.0.0.1:5000
Esperando a un cliente...
Cliente conectado: ('127.0.0.1', 41228)
Recibido: Hola servidor, probando Yoana Álvarez Estévez
Respuesta enviada

```
Cliente:
```
Conectado
Mensaje enviado: Hola servidor, probando Yoana Álvarez Estévez
Respuesta del servidor: ECO: Hola servidor, probando Yoana Álvarez Estévez

```

---

## 11. Fase 8: varios mensajes

Metí un bucle en el cliente y otro en el servidor para mantener una conversación sin reconectar cada vez. Se sale con `SALIR`.

Probé también a cerrar el cliente con Ctrl+C. En ese caso el servidor recibe `b""` en `recv()` y muestra "El cliente ha cerrado la conexión".

**¿Qué significa `recv() == b""`?** Que el otro extremo ha cerrado la conexión de forma ordenada. No es un mensaje vacío normal, es el aviso de que ya no va a mandar más. Si no lo controlo, el servidor se quedaría en un bucle infinito.

---

## 12. Fase 9: operaciones bloqueantes y timeouts

`accept()`, `recv()` y `connect()` pueden quedarse esperando. Eso no es un fallo, pero un programa real tiene que decidir cuánto está dispuesto a esperar.

| Operación | Qué espera |
|---|---|
| `accept()` | Que llegue un cliente nuevo. |
| `recv()` | Que lleguen datos o que el otro extremo cierre. |
| `connect()` | Que la conexión se establezca o falle. |

Experimento: conecté con `nc` y no escribí nada.

- **Sin timeout**, el servidor se quedó esperando para siempre.
- **Con `conexion.settimeout(10)`**, a los 10 segundos saltó `socket.timeout` y el servidor mostró "El cliente ha tardado demasiado".

```
Servidor escuchando en 127.0.0.1:5000
Esperando a un cliente...
Cliente conectado: ('127.0.0.1', 40912)
El cliente ha tardado demasiado
Conexión con el cliente cerrada
Servidor cerrado
```

--- 
## 13. Fase 10: TCP es un flujo de bytes

**¿Por qué `recv(1024)` no significa "recibir un mensaje de 1024 bytes" ni "recibir exactamente un mensaje"?**

Porque `recv(1024)` quiere decir "dame **hasta** 1024 bytes de lo que haya disponible". TCP es un flujo de bytes y no guarda los límites de los mensajes de mi aplicación. Dos `sendall()` seguidos pueden llegar juntos en un solo `recv()`, y un mensaje grande puede llegar partido en varios. En localhost con mensajes pequeños parece que coinciden siempre, pero mi diseño no puede depender de eso.

Por eso hace falta un delimitador, como el salto de línea `\n`, o mandar la longitud del mensaje antes.

```
Servidor escuchando en 127.0.0.1:5000
Esperando a un cliente...
Cliente conectado: ('127.0.0.1', 40456)
Espero 2 segundos para que lleguen todos los mensajes...
Recibido en un solo recv(): b'HOLAMSG|Buenos d\xc3\xadasSALIR'
Mensaje separado: HOLAMSG|Buenos díasSALIR
Conexión con el cliente cerrada
Servidor cerrado
```

```
Servidor escuchando en 127.0.0.1:5000
Esperando a un cliente...
Cliente conectado: ('127.0.0.1', 50354)
Espero 2 segundos para que lleguen todos los mensajes...
Recibido en un solo recv(): b'HOLA\nMSG|Buenos d\xc3\xadas\nSALIR\n'
Mensaje separado: HOLA
Mensaje separado: MSG|Buenos días
Mensaje separado: SALIR
Conexión con el cliente cerrada
Servidor cerrado
```
---

## 14. Fase 11: protocolo de aplicación

Un socket solo transporta bytes. El significado lo define el protocolo que se ponen de acuerdo el cliente y el servidor. Implementé tres comandos sencillos:

| Comando | Respuesta |
|---|---|
| `HOLA\|nombre` | `OK\|Hola nombre` |
| `HORA` | `OK\|HH:MM:SS` |
| `SALIR` | `BYE` |
| cualquier otra cosa | `ERROR\|Comando desconocido` |

El servidor corta el mensaje con `split("|")`, mira la primera parte en mayúsculas y decide qué responder. Cada mensaje termina con `\n`.

```
Servidor escuchando en 127.0.0.1:5000
Esperando a un cliente...
Cliente conectado: ('127.0.0.1', 49248)
Petición: HOLA|Yoana
Respuesta: OK|Hola Yoana
Petición: HORA
Respuesta: OK|21:35:45
Petición: SALIR
Respuesta: BYE
Conexión con el cliente cerrada
Servidor cerrado
```

---

## 15. Fase 12: errores provocados y diagnóstico

Para cada situación indico qué hice, qué error salió y cómo lo diagnosticaría.

### 15.1. Cliente sin servidor

- **Qué hice:** ejecuté `cliente_tcp.py` con el servidor apagado.
- **Error:** `ConnectionRefusedError`, No me sale el error porque lo habiamos corregido con el `try\except`.
- **Diagnóstico:** con `ss -ltn | grep 5000` no sale nada, así que nadie escucha en ese puerto. Solución: arrancar primero el servidor.
```
    No hay servidor escuchando
```
### 15.2. Dos servidores en el mismo puerto

- **Qué hice:** lancé `servidor_tcp.py` en dos terminales.
- **Error:** `OSError: [Errno 98] Address already in use`.
- **Diagnóstico:** `lsof -i :5000` me da el PID del que ya lo tiene. Lo cierro con `kill PID`.
```
    Traceback (most recent call last):
    File "/home/yoana/practica-sockets/servidor_tcp.py", line 10, in <module>
        servidor.bind((HOST, PUERTO))
        ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^
    OSError: [Errno 98] Address already in use
```

### 15.3. Cliente conectado que no envía nada

- **Qué hice:** conecté con `nc` y no escribí.
- **Qué observé:** sin timeout `recv()` se queda esperando siempre, y con `settimeout(10)` salta el timeout a los 10 segundos.
- **Diagnóstico:** una espera larga en `recv()` no es un fallo, es el comportamiento normal de una operación bloqueante.

```
    Servidor escuchando en 127.0.0.1:5000
    Esperando a un cliente...
    Cliente conectado: ('127.0.0.1', 35836)
    Tiempo agotado
    Conexión con el cliente cerrada
    Servidor cerrado
```

---
## 16. Fase 13: UDP

UDP utiliza datagramas y no necesita establecer una conexión previa. Por eso, en el ejemplo básico no necesita `listen()`, `accept()` ni `connect()`.

**Servidor UDP (puerto 5001):**

```python
import socket

HOST = "127.0.0.1"
PORT = 5001

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as servidor:
    servidor.bind((HOST, PORT))
    print(f"UDP escuchando en {HOST}:{PORT}")
    datos, direccion = servidor.recvfrom(1024)
    print("Recibido de", direccion, datos.decode())
    servidor.sendto(b"OK UDP", direccion)
```

**Cliente UDP:**

```python
import socket

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as cliente:
    cliente.sendto(b"Hola UDP", ("127.0.0.1", 5001))
    datos, direccion = cliente.recvfrom(1024)
    print(datos.decode())
```

Con el servidor UDP arrancado, el cliente recibe `OK UDP`.

Si ejecuto el cliente UDP sin tener el servidor arrancado, normalmente se queda esperando en `recvfrom()`, porque UDP no establece una conexión previa ni garantiza que el destinatario esté disponible.

### Prueba 1: cliente y servidor UDP

**Servidor:**

```
UNCONN 0 0 127.0.0.1:5001 0.0.0.0:*
```

**Cliente:**

```
OK UDP
```

`UNCONN` indica que el socket UDP no está conectado. La respuesta `OK UDP` confirma que el servidor ha recibido el mensaje del cliente y le ha enviado una respuesta.
### Comparación TCP / UDP

| TCP | UDP |
|---|---|
| `SOCK_STREAM` | `SOCK_DGRAM` |
| `connect()` / `accept()` | `sendto()` / `recvfrom()` |
| Orientado a conexión | Datagramas sin conexión |
| Flujo de bytes | Conserva los datagramas |
| Entrega fiable y ordenada | No garantiza entrega ni orden |

TCP lo usaría cuando no puedo perder datos (un chat, archivos, comandos). UDP tiene sentido cuando importa más la rapidez que la fiabilidad (juegos, streaming, consultas pequeñas).

---

## 17. Mini-reto: ¿por qué necesitamos concurrencia?

Modifiqué el servidor para que, después de aceptar un cliente, mantuviera la conversación como máximo 30 segundos o hasta recibir `SALIR`. Después hice la prueba:

1. Arranqué el servidor.
2. Conecté el **Cliente A** y lo dejé conectado.
3. Mientras A seguía conectado, arranqué el **Cliente B**.

El Cliente B consiguió establecer la conexión, pero no recibió respuesta
al enviar un mensaje porque el servidor seguía atendiendo al Cliente A.
Cuando escribí SALIR en el Cliente A, el servidor respondió BYE y se cerró.
El Cliente B no pudo continuar la comunicación y apareció un error
ConnectionResetError al intentar recibir una respuesta.
```
    yoana@Ordenador:~/practica-sockets$ python3 cliente_tcp.py
    Conectado. Comandos: HOLA|nombre, HORA, SALIR
    > HOLA
    Traceback (most recent call last):
    File "/home/yoana/practica-sockets/cliente_tcp.py", line 22, in <module>
        respuesta = cliente.recv(1024).decode("utf-8").strip()
                    ~~~~~~~~~~~~^^^^^^
    ConnectionResetError: [Errno 104] Connection reset by peer
```

**Qué observé:** el cliente B no recibió respuesta mientras A estaba conectado. B parece que se conecta (el sistema operativo completa la conexión), pero el servidor no le hace caso.

**Por qué pasa:** mi servidor tiene un solo hilo y hace las cosas en orden: primero `accept()` y después el bucle de `recv()` con A. Mientras está dentro de ese bucle no puede volver a `accept()`, así que no puede atender a B hasta que A termine.

**Arquitectura que propondría (sin implementarla):** que el hilo principal se quede solo en un bucle `while True` haciendo `accept()`, y que por cada cliente aceptado se lance un hilo nuevo  que se encargue de la conversación con ese cliente. Así `accept()` siempre está libre para el siguiente. Esto es justo lo que se hará en el chat multiusuario.

---
## 18. Resumen de los errores y cómo se diagnostican

| Situación | Qué se observa | Cómo se diagnostica |
|---|---|---|
| Cliente sin servidor | `ConnectionRefusedError` | `ss -ltn \| grep 5000` vacío |
| Segundo servidor en el mismo puerto | `Address already in use` | `lsof -i :5000` |
| Cliente conectado sin enviar | `recv()` espera o salta el timeout | Es una operación bloqueante |
| Cliente se cierra | `recv()` devuelve `b""` | Cierre ordenado del otro extremo |
| Servidor termina con cliente conectado | Reset o `BrokenPipe` en el cliente | El otro extremo desapareció |
### Historial de Git

Comando:

    git log --oneline --graph --all

Resultado:

    * 4f553af (HEAD -> develop) Entrega final
    * 722cd20 feat: Mini reto final
    * 03e1561 feat: comparar comunicación TCP y UDP
    * a92029c Fase 12 :errores provocados y diagnóstico
    * d11b176 feat: añadir protocolo básico de comandos
    * 635827a Fase 10 : TCP flujo de bytes
    * f045615 Fase 9 :operaciones bloqueantes y timeouts
    * cd436de Fase 8 : Mantener una conversación: varios mensajes
    * 0fbea19 feat: implementar servidor eco TCP
    * 2ff38dc Fase 5 crear nuestro cliente TCP
    * 3e2a94f fix: cerrar sockets y permitir reutilización del puerto
    * 52ba3ae feat: aceptar primera conexión TCP
    * 5c14ebf feat: crear socket servidor TCP y comprobar puerto en escucha
    * e744876 chore: crear estructura inicial de la práctica

Qué se ve (fácil):

- Cada línea es un **commit**: una foto del proyecto guardada en ese momento.
- El código del principio (`4f553af`, `722cd20`...) es el identificador de cada commit.
- Cada commit representa un cambio o una fase del proyecto.
- `HEAD -> develop` indica que estamos trabajando actualmente en la rama `develop`.
- El último commit es `Entrega final`, donde se guarda la versión final de la práctica.
- El historial muestra los cambios realizados desde la creación del proyecto hasta la entrega final.


---

## 19. Conclusión

Con esta práctica aprendí que un socket es algo que utiliza el sistema operativo y que puedo comprobar con comandos como `ss` y `lsof`. También entendí que no basta con que el programa muestre un mensaje para saber que funciona correctamente. Aprendí la diferencia entre el socket que espera conexiones y el que se utiliza para comunicarse con un cliente, y que si `accept()` se queda esperando no significa que haya un error.

Lo que más me costó fue entender cómo funciona TCP, ya que envía datos y no mensajes completos. Por eso es necesario utilizar separadores, como el salto de línea (`\n`), para saber dónde termina cada mensaje. El mini-reto me ayudó a entender que un servidor que trabaja con un solo hilo no puede atender a varios clientes al mismo tiempo.

Como mejora, intentaría hacer que el servidor vaya guardando los datos recibidos hasta encontrar un salto de línea, en lugar de depender de un solo `recv()`. También utilizaría hilos para poder atender a varios clientes a la vez.
---

## 20. Webgrafía

- Documento de la práctica guiada UT03 de Programación de Servicios y Procesos.
- Documentación de Python, módulo `socket`: https://docs.python.org/3/library/socket.html