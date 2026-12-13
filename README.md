# Práctica guiada UT03 - Sockets

Autora: Yoana Alvarez Estevez

## Fase 1: Servidor TCP en escucha

**¿Qué diferencia existe entre que el programa imprima "Servidor escuchando" y comprobar con ss que el sistema operativo tiene el puerto en LISTEN?**

El `print` solo muestra lo que el programa dice de sí mismo. `ss` consulta al kernel, que es quien realmente gestiona el puerto. Con `ss` compruebo que el puerto está en estado LISTEN y con `lsof` qué proceso lo posee.

Evidencia:

    $ ss -ltn | grep 5000
    LISTEN 0      128         127.0.0.1:5000      0.0.0.0:*
    $ lsof -i :5000
    python3 2162 yoana 3u  IPv4 233935      0t0  TCP localhost:5000 (LISTEN)