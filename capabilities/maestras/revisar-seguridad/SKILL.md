---
name: revisar-seguridad
description: "Busca vulnerabilidades explotables siguiendo los datos desde quien puede atacarlos y descarta falsos positivos. Úsala para revisar código, una PR o un hallazgo de un escáner desde el punto de vista de la seguridad (security review, vulnerability, OWASP, audit, false positive)."
---

# Revisar la seguridad

Un hallazgo es real cuando alguien sin permiso consigue algo que no debía. Necesita un atacante, un camino y un daño.

## 1. Sitúa el código

¿Quién lo ejecuta y con qué privilegios? ¿Quién controla cada entrada? Dibuja las fronteras de confianza: usuario, otra organización, administradora, servicio, dependencia, modelo de IA. Informa sobre el código pedido, pero investiga en todo el repositorio.

**Lo que suele ser de confianza:** configuración de despliegue, variables de entorno y constantes. Una URL que viene de la configuración no es una petición manipulada.

## 2. Recorre desde la entrada hasta el efecto

- **Autorización sobre el objeto**, además de haber iniciado sesión. Compara cada ruta con sus hermanas: la que carece de una comprobación que las demás tienen es sospechosa.
- Inyección en consultas, órdenes, plantillas y rutas de archivo.
- Peticiones que hace el servidor a direcciones elegidas por el usuario.
- **Ciclo de vida** de sesiones, tokens, invitaciones y permisos: ¿siguen valiendo tras caducar, revocar o cambiar de dueño?
- Comprobar y usar en momentos distintos, y dos peticiones a la vez.
- La misma entrada leída de dos formas por el proxy y la aplicación.
- Secretos en registros, errores, historial o artefactos.
- Dependencias con fallos conocidos **que este código alcanza**.
- Cadena de construcción: flujos que ejecutan código de terceros con permisos.
- **Agentes de IA:** texto externo tratado como instrucción, herramientas con más permiso del necesario, salida del modelo usada como orden, memoria envenenada.

## 3. Intenta desmentirlo

Reformula el hallazgo con precisión. Muchos falsos positivos caen ahí. Después:

1. ¿La entrada la controla de verdad un atacante?
2. ¿Hay una validación antes o una protección del marco de trabajo?
3. ¿Qué podía hacer ya esa persona sin el fallo?
4. ¿Puedes demostrarlo de forma segura, en local y con datos ficticios?

Los modelos tienden a ver fallos y a exagerar su gravedad. Un patrón peligroso es una pista, y que en otro sitio fuera explotable no prueba nada aquí.

| Certeza | Condición | Qué haces |
|---|---|---|
| Confirmado | Camino completo demostrado | Informar con gravedad |
| Por verificar | Falta un hecho | Informar aparte y decir cuál |
| Teórico | Buena práctica sin camino | Omitir o agrupar en una línea |

## 4. Informa y busca hermanos

Para cada confirmado: quién ataca, pasos, efecto, `archivo:línea`, arreglo mínimo y prueba que lo bloquee. Busca la misma causa en el resto del código. Enumera lo que no has revisado: el silencio se interpreta como aprobado.

No publiques un fallo sin arreglar ni incluyas secretos reales en el informe.
