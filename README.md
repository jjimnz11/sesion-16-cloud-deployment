# Sesión 16 · Despliegue de una aplicación con Docker

## Qué he preparado

He creado una aplicación web para consultar pedidos ficticios. Introduzco un número de cuatro cifras y veo su estado, el transportista, la entrega prevista y el importe. Puedo probar con `1234` y `5678`. Si escribo un número incorrecto o un pedido que no existe, recibo un mensaje de error.

He elegido Render para realizar el despliegue. He preparado la configuración con el plan `free`, sin base de datos, discos persistentes ni servicios adicionales. No necesito claves de modelos ni datos personales para esta práctica.

## Estado de mi práctica

| Comprobación | Resultado |
| --- | --- |
| Construyo la imagen para Linux AMD64 | Comprobado |
| Ejecuto la app dentro del contenedor | Comprobado |
| Compruebo la interfaz, la API y los recursos estáticos por HTTP | 8 comprobaciones correctas |
| Ejecuto las pruebas automáticas | 7 pruebas correctas |
| Compruebo el usuario sin privilegios | UID 10001 |
| Compruebo la salud del contenedor | `healthy` |
| Apago y elimino el contenedor local de prueba | Comprobado |
| Publico la aplicación en Render | Pendiente |
| Capturo la aplicación funcionando con su URL pública | Pendiente |
| Verifico el apagado del servicio online | Pendiente |

Todavía no doy por terminada la entrega: la comprobación local no sustituye al despliegue online.

## Cómo ejecuto la aplicación

Desde la carpeta `entrega`, construyo la imagen y arranco el contenedor:

```bash
docker build -t sesion16-pedidos:1.0 .
docker run --rm --name sesion16-pedidos -p 127.0.0.1:8000:8000 sesion16-pedidos:1.0
```

Abro `http://localhost:8000`. Con `/salud` compruebo que la aplicación responde. También puedo consultar `/api/pedidos/1234` y `/api/pedidos/5678`.

Para apagarlo desde otra terminal, ejecuto:

```bash
docker stop sesion16-pedidos
```

He usado `--rm` para que Docker elimine el contenedor al detenerse. La imagen permanece guardada, pero no ejecuta ningún proceso.

## Cómo repito la verificación

```bash
python3 verificar.py
```

Con este script construyo la imagen para `linux/amd64`, ejecuto las pruebas y arranco la app con `PORT=10000`, publicado únicamente en `127.0.0.1:18016`. Así compruebo que funciona también con un puerto distinto del predeterminado. Al finalizar guardo las evidencias, detengo el contenedor y lo elimino. Necesito Docker en marcha y el puerto 18016 disponible.

## Buenas prácticas que he aplicado

- Uso una imagen base ligera y fijo las versiones de las dependencias de Python.
- Copio primero las dependencias para aprovechar la caché de construcción.
- Ejecuto la aplicación con el usuario `10001`, sin permisos de administrador.
- Uso Gunicorn como servidor, con el modo de depuración desactivado.
- Escucho en `0.0.0.0` dentro del contenedor y configuro el puerto mediante `PORT`.
- Incluyo un `HEALTHCHECK` y la ruta `/salud`.
- Limito lo que copio a la imagen con `.dockerignore` y excluyo secretos y archivos locales.
- Valido las entradas y diferencio los errores 400 y 404.
- Registro el estado, la duración y un identificador de cada petición, sin guardar su contenido.
- Añado cabeceras de seguridad y muestro los resultados en el navegador como texto.
- Compruebo la ejecución con el sistema de archivos de solo lectura y sin capacidades adicionales.

Los pedidos son públicos y ficticios. No he implementado autenticación ni almacenamiento persistente, por lo que no utilizaría esta versión con pedidos reales.

## Cómo preparo el despliegue

He incluido `render.yaml` con el entorno Docker, el plan gratuito, la región Frankfurt, la ruta de salud `/salud` y el puerto `10000`. Mantengo los despliegues automáticos desactivados para controlar cuándo se ejecuta la práctica.

Para completar la comprobación online, publicaré el código, desplegaré el servicio y abriré su URL HTTPS. Consultaré un pedido y guardaré una captura en la que se vea el resultado y la dirección pública. Después suspenderé el servicio de esta práctica y comprobaré su estado para acreditar que no queda ejecutándose. Al suspenderlo, la URL dejará de servir la aplicación hasta que lo reanude.

## Evidencias que he guardado

- `evidencias/01-build.txt`: construcción real de la imagen.
- `evidencias/02-tests.txt`: resultado de las pruebas automáticas.
- `evidencias/03-http-local.json`: respuestas HTTP, identificador de imagen, usuario y estado de salud.
- `evidencias/04-logs-contenedor.txt`: registros de funcionamiento y peticiones.
- `evidencias/05-apagado-local.json`: estado detenido del contenedor local antes de eliminarlo.

No he creado recursos en AWS para esta práctica. Las evidencias actuales acreditan únicamente las pruebas locales; todavía no he añadido la URL pública ni la confirmación de apagado online.
